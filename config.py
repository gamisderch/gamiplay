import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("BOT_PREFIX", "/")
MAX_QUEUE_SIZE = int(os.getenv("MAX_QUEUE_SIZE", "50"))

# FFmpeg settings
FFMPEG_OPTIONS = {
    'before_options': (
        '-fflags nobuffer '
        '-flags low_delay '
        '-probesize 32 '
        '-analyzeduration 0 '
        '-reconnect 1 '
        '-reconnect_streamed 1 '
        '-reconnect_delay_max 5'
    ),
    'options': '-vn -ac 2 -f s16le -ar 48000',
}

YTDL_OPTIONS = {
    'format': 'ba[acodec=opus]/ba/b',
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',
    'no_cache_dir': True,
}
