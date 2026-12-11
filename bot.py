import os
import time
from datetime import datetime, timedelta
from pytz import timezone
from pyrogram import Client, __version__
from pyrogram.raw.all import layer
from config import Config
import helper.listen as listen_helper      # our own client.listen() (replaces the pyromod package)
from aiohttp import web
from route import web_server
import pyrogram.utils
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
# ----------------------------------------
# 𝐌𝐀𝐃𝐄 𝐁𝐘 𝐒𝐇𝐑𝐄𝐄𝐉𝐈
# 𝐓𝐆 𝐈𝐃 : @𝐏𝐑𝐈𝐍𝐂𝐄_𝐕𝐄𝐆𝐄𝐓𝐀_𝟑𝟔
# 𝐀𝐍𝐘 𝐈𝐒𝐒𝐔𝐄𝐒 𝐎𝐑 𝐀𝐃𝐃𝐈𝐍𝐆 𝐌𝐎𝐑𝐄 𝐓𝐇𝐈𝐍𝐆𝐬 𝐂𝐀𝐍 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌𝐄
# --
pyrogram.utils.MIN_CHANNEL_ID = -1002964099736
# ----------------------------------------
# 𝐌𝐀𝐃𝐄 𝐁𝐘 𝐒𝐇𝐑𝐄𝐄𝐉𝐈
# 𝐓𝐆 𝐈𝐃 : @𝐏𝐑𝐈𝐍𝐂𝐄_𝐕𝐄𝐆𝐄𝐓𝐀_𝟑𝟔
# 𝐀𝐍𝐘 𝐈𝐒𝐒𝐔𝐄𝐒 𝐎𝐑 𝐀𝐃𝐃𝐈𝐍𝐆 𝐌𝐎𝐑𝐄 𝐓𝐇𝐈𝐍𝐆𝐬 𝐂𝐀𝐍 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌𝐄
# --
PORT = Config.PORT
# ----------------------------------------
# 𝐌𝐀𝐃𝐄 𝐁𝐘 𝐒𝐇𝐑𝐄𝐄𝐉𝐈
# 𝐓𝐆 𝐈𝐃 : @𝐏𝐑𝐈𝐍𝐂𝐄_𝐕𝐄𝐆𝐄𝐓𝐀_𝟑𝟔
# 𝐀𝐍𝐘 𝐈𝐒𝐒𝐔𝐄𝐒 𝐎𝐑 𝐀𝐃𝐃𝐈𝐍𝐆 𝐌𝐎𝐑𝐄 𝐓𝐇𝐈𝐍𝐆𝐬 𝐂𝐀𝐍 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌𝐄
# --
class Bot(Client):
    def __init__(self):
        super().__init__(
            name="cosmicbots",
            api_id=Config.API_ID,
            api_hash=Config.API_HASH,
            bot_token=Config.BOT_TOKEN,
            workers=Config.WORKERS,
            plugins={"root": "plugins"},
            sleep_threshold=15,
        )
        self.start_time = time.time()
        listen_helper.install(self)
# ----------------------------------------
# 𝐌𝐀𝐃𝐄 𝐁𝐘 𝐒𝐇𝐑𝐄𝐄𝐉𝐈
# 𝐓𝐆 𝐈𝐃 : @𝐏𝐑𝐈𝐍𝐂𝐄_𝐕𝐄𝐆𝐄𝐓𝐀_𝟑𝟔
# 𝐀𝐍𝐘 𝐈𝐒𝐒𝐔𝐄𝐒 𝐎𝐑 𝐀𝐃𝐃𝐈𝐍𝐆 𝐌𝐎𝐑𝐄 𝐓𝐇𝐈𝐍𝐆𝐬 𝐂𝐀𝐍 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌𝐄
# --
    async def start(self):
        if Config.WEBHOOK:                       # open the web port FIRST so Render sees the service as live
            app = web.AppRunner(await web_server())
            await app.setup()
            await web.TCPSite(app, "0.0.0.0", PORT).start()
        await super().start()
        me = await self.get_me()
        self.mention = me.mention
        self.username = me.username
        self.uptime = Config.BOT_UPTIME
        try:                                     # the old connection test was never awaited, so it tested nothing
            from helper.database import rexbots
            await rexbots._client.admin.command("ping")
            print("MongoDB connection OK")
        except Exception as e:
            print(f"WARNING: MongoDB is not reachable (check DB_URL and Atlas Network Access): {e}")
        print(f"{me.first_name} Is Started.....✨️")
        uptime_seconds = int(time.time() - self.start_time)
        uptime_string = str(timedelta(seconds=uptime_seconds))
        for chat_id in [Config.LOG_CHANNEL, Config.SUPPORT_CHAT]:
            if not chat_id:
                continue
            try:
                curr = datetime.now(timezone("Asia/Kolkata"))
                date = curr.strftime('%d %B, %Y')
                time_str = curr.strftime('%I:%M:%S %p')
                await self.send_photo(
                    chat_id=chat_id,
                    photo=Config.START_PIC,
                    caption=(
                        "**I ʀᴇsᴛᴀʀᴛᴇᴅ ᴀɢᴀɪɴ !**\n\n"
                        f"ɪ ᴅɪᴅɴ'ᴛ sʟᴇᴘᴛ sɪɴᴄᴇ​: `{uptime_string}`"
                    ),
                    reply_markup=InlineKeyboardMarkup(
                        [[InlineKeyboardButton("ᴜᴘᴅᴀᴛᴇs", url="https://t.me/Cosmic_Bots")]]
                    )
                )
            except Exception as e:
                print(f"Failed to send message in chat {chat_id}: {e}")

Bot().run()
# ----------------------------------------
# 𝐌𝐀𝐃𝐄 𝐁𝐘 𝐒𝐇𝐑𝐄𝐄𝐉𝐈
# 𝐓𝐆 𝐈𝐃 : @𝐏𝐑𝐈𝐍𝐂𝐄_𝐕𝐄𝐆𝐄𝐓𝐀_𝟑𝟔
# 𝐀𝐍𝐘 𝐈𝐒𝐒𝐔𝐄𝐒 𝐎𝐑 𝐀𝐃𝐃𝐈𝐍𝐆 𝐌𝐎𝐑𝐄 𝐓𝐇𝐈𝐍𝐆𝐬 𝐂𝐀𝐍 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌𝐄
# --
