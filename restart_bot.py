import os
import subprocess

SESSION_FILE = "bot_session.session"
BOT_SCRIPT = "bot.py"

if os.path.exists(SESSION_FILE):
    os.remove(SESSION_FILE)
    print(f"🗑️ تم حذف ملف الجلسة: {SESSION_FILE}")
else:
    print(f"🟢 ملف الجلسة غير موجود: {SESSION_FILE}")

print("🚀 جاري تشغيل البوت...")
subprocess.run(["python", BOT_SCRIPT])

