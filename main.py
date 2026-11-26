import asyncio
import os
import time
from typing import Dict
from telethon import TelegramClient, events
from telethon.sessions import StringSession
from telethon.tl.types import UserStatusOnline

API_ID = int(os.environ.get("API_ID", "0"))
API_HASH = os.environ.get("API_HASH", "")
SESSION_STRING = os.environ.get("SESSION_STRING", "")

# الحالات: auto (تلقائي عند عدم الاتصال) | sleep (نائم) | busy (مشغول)
MODE = os.environ.get("AWAY_MODE", "auto").strip().lower()
COOLDOWN_SECONDS = int(os.environ.get("COOLDOWN_SECONDS", "3600"))

REPLIES: Dict[str, str] = {
    "sleep": os.environ.get(
        "SLEEP_MSG", "😴 هذا الشخص نائم حالياً، سأرد عليك فور استيقاظي."
    ),
    "busy": os.environ.get(
        "BUSY_MSG", "⏳ أنا مشغول حالياً، سأعاود التواصل معك في أقرب وقت."
    ),
}

if not API_ID or not API_HASH or not SESSION_STRING:
  raise RuntimeError(
      "يرجى ضبط API_ID و API_HASH و SESSION_STRING في Railway."
  )

client = TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH)
last_replied: Dict[int, float] = {}


async def is_offline() -> bool:
  me = await client.get_me()
  return not isinstance(me.status, UserStatusOnline)


@client.on(events.NewMessage(outgoing=True, chats="me"))
async def saved_control(event: events.NewMessage.Event) -> None:
  global MODE
  txt = (event.raw_text or "").strip()
  if txt == "وضع نائم":
    MODE = "sleep"
    await event.reply("✅ تم التبديل إلى وضع: **نائم**")
  elif txt == "وضع مشغول":
    MODE = "busy"
    await event.reply("✅ تم التبديل إلى وضع: **مشغول**")
  elif txt == "وضع تلقائي":
    MODE = "auto"
    await event.reply("✅ تم التبديل إلى الوضع **التلقائي**")


@client.on(events.NewMessage(incoming=True, func=lambda e: e.is_private))
async def on_private_msg(event: events.NewMessage.Event) -> None:
  sender = await event.get_sender()
  if not sender or getattr(sender, "bot", False) or getattr(sender, "is_self", False):
    return

  if MODE in ("sleep", "busy"):
    chosen_mode = MODE
  else:
    if not await is_offline():
      return
    chosen_mode = "sleep"

  now = time.monotonic()
  if now - last_replied.get(sender.id, 0.0) < COOLDOWN_SECONDS:
    return

  last_replied[sender.id] = now
  await event.reply(REPLIES.get(chosen_mode, REPLIES["sleep"]))


async def main() -> None:
  await client.start()
  print("✅ الرد التلقائي على الحساب يعمل الآن...")
  await client.run_until_disconnected()


if __name__ == "__main__":
  asyncio.run(main())
