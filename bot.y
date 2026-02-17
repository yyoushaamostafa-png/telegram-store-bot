from telethon import TelegramClient, events, Button

API_ID = 34360660
API_HASH = "91f5c3a42eda53f0f3dc7236785262c4"
BOT_TOKEN = "8487681855:AAEtc6i5ravOkSm6CNcCERamtTsXuqq1s5o"

SYRIATEL_CODE = "72905210"  # بدل رقم سيرياتيل كاش الأصلي، للخصوصية

client = TelegramClient("bot_session", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

@client.on(events.NewMessage(pattern="/start"))
async def start(event):
    await event.respond(f"✅ البوت شغال\n\nللدفع، استخدم كود سيرياتيل كاش: {SYRIATEL_CODE}")

print("✅ bot is running...")
client.run_until_disconnected()
