import os
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ.get("API_ID", "17204392"))
API_HASH = os.environ.get("API_HASH", "765abc4c9b099804a41941d479874f1b")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "1919645767:AAHQY6911NN3MfELUdpJcjOhU3f7A07z5sY").strip()

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN غير موجود في متغيرات البيئة!")

client = TelegramClient(StringSession(), API_ID, API_HASH)

# الأوضاع المتاحة للتحكم من محادثة البوت
MODES = {
    "وضع نائم": "😴 الحساب في وضع نائم حالياً، سأرد عليك فور استيقاظي.",
    "وضع مشغول": "⏳ الحساب في وضع مشغول حالياً، سأعاود التواصل معك قريباً.",
    "وضع تلقائي": "🤖 تم تفعيل الوضع التلقائي، شكراً لرسالتك وسيتم الرد عليك في أقرب وقت.",
}

current_mode = "وضع مشغول"
replied_users = set()


@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
async def handle_private_message(event):
    global current_mode
    text = (event.raw_text or "").strip()

    # أوامر تغيير الوضع من المستخدم
    if text in MODES:
        current_mode = text
        replied_users.clear()
        await event.reply(f"✅ تم تغيير الوضع إلى: **{current_mode}**")
        return

    if text == "ايقاف الرد" or text == "إيقاف الرد":
        current_mode = "متوقف"
        await event.reply("🛑 تم إيقاف الرد التلقائي.")
        return

    if text == "حالة":
        await event.reply(f"📌 الوضع الحالي: **{current_mode}**")
        return

    # الرد التلقائي عند تفعيل وضع من الأوضاع
    if current_mode in MODES and event.sender_id not in replied_users:
        replied_users.add(event.sender_id)
        await event.reply(MODES[current_mode])


async def main():
    await client.start(bot_token=BOT_TOKEN)
    print("✅ البوت يعمل الآن بنجاح عبر BOT_TOKEN...")
    await client.run_until_disconnected()


if __name__ == "__main__":
    client.loop.run_until_complete(main())
