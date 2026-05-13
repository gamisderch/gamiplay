import asyncio
import disnake
import yt_dlp
from config import YTDL_OPTIONS, FFMPEG_OPTIONS

ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)

class YTDLSource(disnake.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)
        self.data = data
        self.title = data.get('title')
        self.url = data.get('url')
        self.duration = data.get('duration')

    @classmethod
    async def from_url(cls, url, *, loop=None, stream=True):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=not stream))

        if 'entries' in data:
            data = data['entries'][0]

        filename = data['url'] if stream else ytdl.prepare_filename(data)
        return cls(disnake.FFmpegPCMAudio(filename, **FFMPEG_OPTIONS), data=data)

class MusicPlayer:
    def __init__(self, bot, guild_id):
        self.bot = bot
        self.guild_id = guild_id
        self.queue = asyncio.Queue()
        self.next = asyncio.Event()
        self.vc = None
        self.current = None
        self.loop = bot.loop
        self.bot.loop.create_task(self.player_loop())

    async def player_loop(self):
        await self.bot.wait_until_ready()

        while not self.bot.is_closed():
            self.next.clear()

            try:
                # Wait for the next song. If we timeout, we might want to disconnect.
                async with asyncio.timeout(300): # 5 minutes idle
                    source = await self.queue.get()
            except asyncio.TimeoutError:
                return self.destroy()

            self.current = source
            guild = self.bot.get_guild(self.guild_id)
            if not guild or not guild.voice_client:
                return self.destroy()

            self.vc = guild.voice_client
            self.vc.play(source, after=lambda e: self.bot.loop.call_soon_threadsafe(self.next.set))
            
            await self.next.wait()
            self.current = None

    def destroy(self):
        return self.bot.loop.create_task(self.bot.get_guild(self.guild_id).voice_client.disconnect())
