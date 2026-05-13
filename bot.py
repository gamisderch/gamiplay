import disnake
from disnake.ext import commands
import os
from config import TOKEN
from player import YTDLSource, MusicPlayer

intents = disnake.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = commands.InteractionBot(intents=intents)
players = {}

def get_player(inter):
    if inter.guild_id not in players:
        players[inter.guild_id] = MusicPlayer(bot, inter.guild_id)
    return players[inter.guild_id]

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')

@bot.slash_command(description="Play a song from YouTube or SoundCloud")
async def play(inter: disnake.ApplicationCommandInteraction, query: str):
    await inter.response.defer()
    
    if not inter.author.voice:
        return await inter.edit_original_message(content="Вы должны быть в голосовом канале!")

    if not inter.guild.voice_client:
        await inter.author.voice.channel.connect()

    player = get_player(inter)
    
    try:
        source = await YTDLSource.from_url(query, loop=bot.loop, stream=True)
        await player.queue.put(source)
        await inter.edit_original_message(content=f"Добавлено в очередь: **{source.title}**")
    except Exception as e:
        await inter.edit_original_message(content=f"Ошибка: {e}")

@bot.slash_command(description="Skip the current song")
async def skip(inter: disnake.ApplicationCommandInteraction):
    if not inter.guild.voice_client or not inter.guild.voice_client.is_playing():
        return await inter.response.send_message("Сейчас ничего не играет.", ephemeral=True)
    
    inter.guild.voice_client.stop()
    await inter.response.send_message("Трек пропущен.")

@bot.slash_command(description="Stop the player and leave")
async def stop(inter: disnake.ApplicationCommandInteraction):
    if not inter.guild.voice_client:
        return await inter.response.send_message("Я не в голосовом канале.", ephemeral=True)

    if inter.guild_id in players:
        players[inter.guild_id].destroy()
        del players[inter.guild_id]
        
    await inter.response.send_message("Воспроизведение остановлено.")

if __name__ == "__main__":
    bot.run(TOKEN)
