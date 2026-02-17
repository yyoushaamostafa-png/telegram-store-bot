from telethon import TelegramClient, events, Button
import json, os, datetime, random

# ========== إعدادات البوت ==========
API_ID = 34360660
API_HASH = "91f5c3a42eda53f0f3dc7236785262c4"
BOT_TOKEN = "8487681855:AAEvrh6At0QXQt1EztTLsCpzcK9lrxdNRPs"

ADMIN_ID = 6862402868
SUPPORT_USERNAME = "TOTA09R"

SERIAL_CASH_CODE = "72905210"
MIN_DEPOSIT = 50

USERS_FILE = "users.json"
ORDERS_FILE = "orders.json"
STATES_FILE = "states.json"

# ========== الباقات ==========
FREEFIRE_PACKS = {"110":120,"221":230,"583":560}
PUBG_PACKS = {"60":115,"325":550}

SOCIAL_PACKS = {
    "insta_followers": {"name":"100 متابع انستغرام","price":100},
    "insta_likes": {"name":"100 لايك","price":120}
}

NUMBERS = {
    "vietnam": ["+84396592292","+84396591210"],
    "germany": ["+4915750154467","+4915781293140"]
}

# ========== أدوات ==========
def load(file, default):
    if not os.path.exists(file):
        return default
    with open(file,"r",encoding="utf-8") as f:
        return json.load(f)

def save(file, data):
    with open(file,"w",encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(uid):
    users = load(USERS_FILE,{})
    users.setdefault(str(uid), {"balance":0,"spent":0})
    save(USERS_FILE, users)
    return users[str(uid)]

def set_user(uid, data):
    users = load(USERS_FILE,{})
    users[str(uid)] = data
    save(USERS_FILE, users)

def add_order(o):
    orders = load(ORDERS_FILE,[])
    orders.append(o)
    save(ORDERS_FILE, orders)

def order_id():
    return int(datetime.datetime.now().timestamp()*1000)

# ========== دالة تنسيق رسائل الطلب ==========
def format_order_message(order, status_text):
    date_str = datetime.datetime.strptime(order["date"], "%Y-%m-%d %H:%M:%S.%f").strftime("%d-%m-%Y %H:%M")
    type_name = {"number":"طلب رقم جديد","ff":"Free Fire","pubg":"PUBG","social":"رشق"}[order["type"]]
    
    msg = (
        "🌟══════════════🌟\n"
        f"📱 {type_name}!\n"
        f"💳 رقم الطلب: #ID{order['id']}\n"
    )
    if order["type"]=="number":
        msg += f"🌍 الدولة: {order['country']}\n📞 الرقم: {order['number']}\n"
    elif order["type"] in ["ff","pubg"]:
        msg += f"🎮 الباقة: {order.get('pack','')}\n🆔 ID اللعبة: {order.get('game_id','')}\n"
    elif order["type"]=="social":
        msg += f"📌 الخدمة: {SOCIAL_PACKS[order['key']]['name']}\n🔗 الرابط: {order.get('link','')}\n"
    
    msg += (
        f"👤 المستخدم: {order['user_id']}\n"
        f"🕒 التاريخ: {date_str}\n\n"
        f"⏳ الحالة: {status_text}\n"
        "🌟══════════════🌟"
    )
    return msg

# ========== تشغيل البوت ==========
bot = TelegramClient("store_bot", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# ========== القائمة الرئيسية ==========
def main_menu():
    return [
        [Button.inline("🎮 Free Fire","ff"), Button.inline("🎯 PUBG","pubg")],
        [Button.inline("📲 رشق","social"), Button.inline("📱 أرقام","numbers")],
        [Button.inline("💳 شحن","deposit"), Button.inline("👤 حسابي","account")],
        [Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]
    ]

# ========== /start ==========
@bot.on(events.NewMessage(pattern="/start"))
async def start(e):
    get_user(e.sender_id)
    await e.respond("👋 أهلاً بك في متجرنا", buttons=main_menu())

# ========== أزرار البوت ==========
@bot.on(events.CallbackQuery)
async def cb(e):
    uid = e.sender_id
    data = e.data.decode()
    states = load(STATES_FILE,{})
    user = get_user(uid)

    if data == "account":
        await e.edit(f"👤 حسابك\n💰 الرصيد: {user['balance']} ل.س")
        return

    if data == "deposit":
        states[str(uid)]={"a":"deposit"}
        save(STATES_FILE,states)
        await e.edit(f"💳 حوّل على الكود:\n`{SERIAL_CASH_CODE}`\nثم أرسل صورة التحويل")
        return

    if data == "ff":
        await e.edit("🎮 اختر باقة Free Fire", buttons=[
            [Button.inline(f"{k} 💎 - {v} ل.س","ff|"+k)] for k,v in FREEFIRE_PACKS.items()
        ])
        return

    if data.startswith("ff|"):
        pack=data.split("|")[1]
        states[str(uid)]={"a":"ff_id","pack":pack}
        save(STATES_FILE,states)
        await e.edit("✍️ أرسل ID اللعبة")
        return

    if data == "pubg":
        await e.edit("🎯 اختر باقة PUBG", buttons=[
            [Button.inline(f"{k} UC - {v} ل.س","pubg|"+k)] for k,v in PUBG_PACKS.items()
        ])
        return

    if data.startswith("pubg|"):
        pack=data.split("|")[1]
        states[str(uid)]={"a":"pubg_id","pack":pack}
        save(STATES_FILE,states)
        await e.edit("✍️ أرسل ID اللعبة")
        return

    if data == "social":
        await e.edit("📲 اختر خدمة الرشق", buttons=[
            [Button.inline(v["name"],"s|"+k)] for k,v in SOCIAL_PACKS.items()
        ])
        return

    if data.startswith("s|"):
        key=data.split("|")[1]
        states[str(uid)]={"a":"social","key":key}
        save(STATES_FILE,states)
        await e.edit("🔗 أرسل الرابط")
        return

    if data == "numbers":
        country=random.choice(list(NUMBERS))
        number=random.choice(NUMBERS[country])
        oid=order_id()
        order={
            "id":oid,
            "user_id":uid,
            "type":"number",
            "country":country,
            "number":number,
            "status":"معلق",
            "date": str(datetime.datetime.now())
        }
        add_order(order)
        text = format_order_message(order, "معلق – بانتظار موافقة الإدارة")

        await bot.send_message(
            ADMIN_ID,
            text,
            buttons=[[Button.inline("✅ قبول", f"admin_ok|{oid}"),
                      Button.inline("❌ رفض", f"admin_no|{oid}")]]
        )

        await bot.send_message(uid, text, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
        await e.edit(f"📱 رقمك: `{number}`\n⏳ بانتظار التفعيل")
        return

# ========== رسائل المستخدم ==========
@bot.on(events.NewMessage)
async def msg(e):
    if not e.is_private:
        return

    uid=e.sender_id
    states=load(STATES_FILE,{})
    st=states.get(str(uid))
    if not st:
        return

    user=get_user(uid)

    # ===== ألعاب FF =====
    if st["a"]=="ff_id":
        price=FREEFIRE_PACKS[st["pack"]]
        if user["balance"]<price:
            await e.reply("❌ رصيد غير كافي")
            return
        user["balance"]-=price
        set_user(uid,user)
        oid=order_id()
        order={"id":oid,"user_id":uid,"type":"ff","pack":st["pack"],"game_id":e.text,"price":price,"status":"معلق","date":str(datetime.datetime.now())}
        add_order(order)
        text=format_order_message(order, "معلق – بانتظار موافقة الإدارة")
        await bot.send_message(ADMIN_ID, text, buttons=[[Button.inline("✅ قبول", f"admin_ok|{oid}"),Button.inline("❌ رفض", f"admin_no|{oid}")]])
        await bot.send_message(uid, text, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
        states.pop(str(uid)); save(STATES_FILE,states)
        await e.reply("✅ تم تقديم الطلب")
        return

    # ===== ألعاب PUBG =====
    if st["a"]=="pubg_id":
        price=PUBG_PACKS[st["pack"]]
        if user["balance"]<price:
            await e.reply("❌ رصيد غير كافي")
            return
        user["balance"]-=price
        set_user(uid,user)
        oid=order_id()
        order={"id":oid,"user_id":uid,"type":"pubg","pack":st["pack"],"game_id":e.text,"price":price,"status":"معلق","date":str(datetime.datetime.now())}
        add_order(order)
        text=format_order_message(order, "معلق – بانتظار موافقة الإدارة")
        await bot.send_message(ADMIN_ID, text, buttons=[[Button.inline("✅ قبول", f"admin_ok|{oid}"),Button.inline("❌ رفض", f"admin_no|{oid}")]])
        await bot.send_message(uid, text, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
        states.pop(str(uid)); save(STATES_FILE,states)
        await e.reply("✅ تم تقديم الطلب")
        return

    # ===== رشق =====
    if st["a"]=="social":
        price=SOCIAL_PACKS[st["key"]]["price"]
        if user["balance"]<price:
            await e.reply("❌ رصيد غير كافي")
            return
        user["balance"]-=price
        set_user(uid,user)
        oid=order_id()
        order={"id":oid,"user_id":uid,"type":"social","key":st["key"],"link":e.text,"price":price,"status":"معلق","date":str(datetime.datetime.now())}
        add_order(order)
        text=format_order_message(order, "معلق – بانتظار موافقة الإدارة")
        await bot.send_message(ADMIN_ID, text, buttons=[[Button.inline("✅ قبول", f"admin_ok|{oid}"),Button.inline("❌ رفض", f"admin_no|{oid}")]])
        await bot.send_message(uid, text, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
        states.pop(str(uid)); save(STATES_FILE,states)
        await e.reply("✅ تم تقديم الطلب")
        return

    # ===== شحن =====
    if st["a"]=="deposit" and e.photo:
        await bot.send_message(ADMIN_ID,"💳 طلب شحن جديد", file=e.photo)
        states.pop(str(uid)); save(STATES_FILE,states)
        await e.reply("⏳ تم إرسال طلب الشحن للإدارة", buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
        return

# ========== أزرار قبول/رفض للإدمن ==========
@bot.on(events.CallbackQuery)
async def admin_actions(e):
    data = e.data.decode()
    if not data.startswith("admin_"): return
    if e.sender_id != ADMIN_ID:
        await e.answer("❌ مو مسموح", alert=True)
        return

    action, oid = data.split("|")
    oid = int(oid)
    orders = load(ORDERS_FILE, [])

    for o in orders:
        if o["id"]==oid:
            if action=="admin_ok":
                o["status"]="مكتمل"
                save(ORDERS_FILE, orders)
                msg=format_order_message(o, "✅ تم قبول الطلب وتنفيذه")
                await e.edit("✅ تم قبول الطلب")
                await bot.send_message(o["user_id"], msg, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
                return

            if action=="admin_no":
                o["status"]="مرفوض"
                save(ORDERS_FILE, orders)
                if "price" in o:
                    user=get_user(o["user_id"])
                    user["balance"]+=o["price"]
                    user["spent"]-=o["price"]
                    set_user(o["user_id"], user)
                msg=format_order_message(o, "❌ تم رفض الطلب")
                await e.edit("❌ تم رفض الطلب")
                await bot.send_message(o["user_id"], msg, buttons=[[Button.url("💬 الدعم الفني", f"https://t.me/{SUPPORT_USERNAME}")]])
                return

# ========== تشغيل البوت ==========
print("✅ BOT RUNNING")
bot.run_until_disconnected()
