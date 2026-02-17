from telethon import TelegramClient, events, Button
import json, os, datetime, random, time

# ================== الإعدادات ==================
API_ID = 34360660
API_HASH = "91f5c3a42eda53f0f3dc7236785262c4"
BOT_TOKEN = "8487681855:AAEvrh6At0QXQt1EztTLsCpzcK9lrxdNRPs"

ADMIN_USERNAME = "L4TO1"
ADMIN_ID = None

SERIAL_CASH_CODE = "72905210"
MIN_DEPOSIT = 50

USERS_FILE = "users.json"
ORDERS_FILE = "orders.json"
USER_STATES_FILE = "user_states.json"

# ===== وضع الاختبار =====
TEST_MODE = False
ADMIN_TEST_BALANCE = 999999

# ================== الباقات ==================
FREEFIRE_PACKS = {"110":120,"221":230,"583":560,"1160":1100,"2420":2200}
PUBG_PACKS = {"60":115,"325":550,"660":1072,"1800":2600}
SOCIAL_PACKS = {
    "insta_followers": {"name":"100 متابع إنستغرام (ريلز-منشور)","price":100},
    "insta_likes": {"name":"100 لايك إنستغرام (ريلز-منشور)","price":120}
}

# ================== أدوات ==================
def load_json(file, default):
    if not os.path.exists(file) or os.path.getsize(file) == 0:
        return default
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(uid):
    users = load_json(USERS_FILE, {})
    if str(uid) not in users:
        users[str(uid)] = {"balance":0,"spent":0}
        save_json(USERS_FILE, users)
    return users[str(uid)]

def save_user(uid, data):
    users = load_json(USERS_FILE, {})
    users[str(uid)] = data
    save_json(USERS_FILE, users)

def generate_id():
    return int(datetime.datetime.now().timestamp()*1000)+random.randint(0,999)

# ================== تشغيل البوت ==================
client = TelegramClient("store_bot", API_ID, API_HASH).start(bot_token=BOT_TOKEN)

# ================== القوائم ==================
def main_menu(is_admin=False):
    buttons = [
        [Button.inline("🎮 Free Fire", b"ff"), Button.inline("🎯 PUBG", b"pubg")],
        [Button.inline("📲 الرشق", b"social")],
        [Button.inline("💳 شحن رصيد", b"deposit")],
        [Button.inline("👤 حسابي", b"account")],
        [Button.inline("📄 طلباتي", b"orders")],
        [Button.url("💬 الدعم", "https://t.me/TOTA09R")]
    ]
    if is_admin:
        buttons.append([Button.inline("🛠 لوحة الأدمن", b"admin")])
    return buttons

def back_button():
    return [Button.inline("🔙 رجوع", b"back")]

# ================== /start ==================
@client.on(events.NewMessage(pattern="/start"))
async def start(event):
    global ADMIN_ID
    if ADMIN_ID is None:
        ADMIN_ID = (await client.get_entity(ADMIN_USERNAME)).id
    user = get_user(event.sender_id)
    if event.sender_id == ADMIN_ID and TEST_MODE:
        user["_real_balance"] = user.get("balance",0)
        user["balance"] = ADMIN_TEST_BALANCE
        save_user(event.sender_id, user)
    await event.respond(
        f"- اهـلاً بك في بوت اللـــيــدر ـ𝐿𝑒𝑎𝑑𝑒𝑟 STORE 🛍️\n"
        f"• البوت مختصم لشحن الالعاب ورشق التطبيقات🧞‍♂️\n"
        f"• سارع بتجربة أسرع وافضل الخدمات⚡\n"
        f"🆔| ايديك: {event.sender_id}\n"
        f"💎| رصيدك في البوت: {user['balance']} ل.س",
        buttons=main_menu(event.sender_id==ADMIN_ID)
    )

# ================== CallbackQuery ==================
@client.on(events.CallbackQuery)
async def cb(event):
    global TEST_MODE
    uid = event.sender_id
    data = event.data.decode()
    states = load_json(USER_STATES_FILE, {})
    user = get_user(uid)
    is_admin = uid == ADMIN_ID

    # ===== حسابي =====
    if data == "account":
        await event.edit(
            f"👤 حسابك\n💰 الرصيد: {user['balance']} ل.س\n📊 المصروف: {user['spent']} ل.س",
            buttons=back_button()
        )

    # ===== طلباتي =====
    elif data == "orders":
        orders = load_json(ORDERS_FILE, [])
        my_orders = [o for o in orders if o["uid"]==uid]
        if not my_orders:
            await event.edit("لا يوجد طلبات", buttons=back_button())
        else:
            txt = "📄 طلباتك:\n\n"
            for o in my_orders[-5:]:
                tag = " 🧪 [اختبار]" if o.get("test_mode") else ""
                txt += f"#{o['id']} | {o['type']} | {o['status']}{tag}\n"
            await event.edit(txt, buttons=back_button())

    # ===== شحن رصيد =====
    elif data == "deposit":
        states[str(uid)] = {"action":"deposit"}
        save_json(USER_STATES_FILE, states)
        await event.edit(
            f"💳 شحن سيرياتيل كاش\n🔢 الكود: `{SERIAL_CASH_CODE}`\n⬇️ الحد الأدنى: {MIN_DEPOSIT}\n📸 أرسل صورة التحويل",
            buttons=back_button()
        )

    # ===== Free Fire =====
    elif data == "ff":
        btns = [[Button.inline(k, f"buy_ff|{k}".encode()) ] for k in FREEFIRE_PACKS]
        btns.append(back_button())
        await event.edit("اختر باقة Free Fire", buttons=btns)

    elif data.startswith("buy_ff"):
        pack = data.split("|")[1]
        price = FREEFIRE_PACKS[pack]
        await event.respond(
            f"الفئة: Free Fire\nالمنتج: {pack}\nالسعر بالليرة: {price}\n\nأدخل معرف اللاعب (Player ID):",
            buttons=back_button()
        )
        states[str(uid)] = {"action":"ff_id","pack":pack,"price":price,"start_time":time.time()}
        save_json(USER_STATES_FILE, states)

    # ===== PUBG =====
    elif data == "pubg":
        btns = [[Button.inline(k, f"buy_pubg|{k}".encode()) ] for k in PUBG_PACKS]
        btns.append(back_button())
        await event.edit("اختر باقة PUBG", buttons=btns)

    elif data.startswith("buy_pubg"):
        pack = data.split("|")[1]
        price = PUBG_PACKS[pack]
        await event.respond(
            f"الفئة: PUBG\nالمنتج: {pack}\nالسعر بالليرة: {price}\n\nأدخل معرف اللاعب (Player ID):",
            buttons=back_button()
        )
        states[str(uid)] = {"action":"pubg_id","pack":pack,"price":price,"start_time":time.time()}
        save_json(USER_STATES_FILE, states)

    # ===== الرشق =====
    elif data == "social":
        btns = [[Button.inline(v["name"], f"buy_social|{k}".encode())] for k,v in SOCIAL_PACKS.items()]
        btns.append(back_button())
        await event.edit("اختر خدمة الرشق", buttons=btns)

    elif data.startswith("buy_social"):
        key = data.split("|")[1]
        await event.respond(
            f"الفئة: الرشق\nالمنتج: {SOCIAL_PACKS[key]['name']}\nالسعر بالليرة: {SOCIAL_PACKS[key]['price']}\n\nأدخل الرابط:",
            buttons=back_button()
        )
        states[str(uid)] = {"action":"social_link","key":key,"price":SOCIAL_PACKS[key]['price'],"start_time":time.time()}
        save_json(USER_STATES_FILE, states)

    # ===== لوحة الأدمن =====
    elif data == "admin" and is_admin:
        await event.edit(
            "🛠 لوحة الأدمن",
            buttons=[
                [Button.inline("📢 بث جماعي", b"broadcast")],
                [Button.inline("🧪 وضع الاختبار", b"admin_test")],
                [Button.inline("🗂 إدارة الطلبات", b"admin_orders")],
                [Button.inline("🔙 رجوع", b"back")]
            ]
        )

    elif data == "broadcast" and is_admin:
        states[str(uid)] = {"action":"broadcast"}
        save_json(USER_STATES_FILE, states)
        await event.edit("✍️ أرسل رسالة البث", buttons=back_button())

    elif data == "admin_test" and is_admin:
        user["_real_balance"] = user.get("balance",0)
        TEST_MODE = not TEST_MODE
        if TEST_MODE:
            user["balance"] = ADMIN_TEST_BALANCE
            msg = "🧪 تم تفعيل وضع الاختبار\n💰 رصيد وهمي جاهز للتجربة"
        else:
            user["balance"] = user["_real_balance"]
            msg = "♻️ تم إيقاف وضع الاختبار\nتم استرجاع الرصيد الحقيقي"
        save_user(uid, user)
        await event.answer(msg, alert=True)

    # ===== إدارة الطلبات للأدمن مع أزرار ✅ و ❌ =====
    elif data == "admin_orders" and is_admin:
        orders = load_json(ORDERS_FILE, [])
        if not orders:
            await event.edit("لا يوجد طلبات حالياً", buttons=back_button())
        else:
            txt = "🗂 الطلبات المعلقة:\n\n"
            btns = []
            for o in orders[-10:]:
                if o["status"] == "معلق":
                    tag = " 🧪 [اختبار]" if o.get("test_mode") else ""
                    txt += f"#{o['id']} | {o['type']}{tag}\n"
                    btns.append([
                        Button.inline(f"✅ {o['id']}", f"approve|{o['id']}"),
                        Button.inline(f"❌ {o['id']}", f"reject|{o['id']}")
                    ])
            btns.append(back_button())
            await event.edit(txt, buttons=btns)

    # ===== قبول / رفض الطلبات مع الوقت المستغرق =====
    elif data.startswith("approve") and is_admin:
        order_id = int(data.split("|")[1])
        orders = load_json(ORDERS_FILE, [])
        for o in orders:
            if o["id"]==order_id:
                o["status"]="تم القبول"
                end_time = time.time()
                elapsed = int(end_time - o.get("start_time", end_time))
                save_json(ORDERS_FILE, orders)
                u = get_user(o["uid"])
                if not o.get("test_mode"):
                    u["balance"] -= o.get("price",0)
                    save_user(o["uid"], u)
                await client.send_message(
                    o["uid"],
                    f"✅ تم إتمام طلبك بنجاح\n\n"
                    f"الفئة: {o['type']}\n"
                    f"المنتج: {o.get('pack',o.get('key',''))}\n"
                    f"السعر: {o.get('price')} ل.س\n"
                    f"معرف اللاعب: {o.get('info','')}\n"
                    f"رقم الطلب: {o['id']}\n"
                    f"الوقت المستغرق: {elapsed} ثانية\n"
                    f"رصيدك الحالي: {u['balance']} ل.س"
                )
                break
        await event.answer("✅ تم القبول", alert=True)

    elif data.startswith("reject") and is_admin:
        order_id = int(data.split("|")[1])
        orders = load_json(ORDERS_FILE, [])
        for o in orders:
            if o["id"]==order_id:
                o["status"]="مرفوض"
                u = get_user(o["uid"])
                if not o.get("test_mode"):
                    u["balance"] += o.get("price",0)
                    save_user(o["uid"], u)
                save_json(ORDERS_FILE, orders)
                await client.send_message(o["uid"], f"❌ طلبك #{o['id']} تم رفضه وتم ارجاع الرصيد")
                break
        await event.answer("❌ تم الرفض", alert=True)

    # ===== رجوع =====
    elif data == "back":
        states.pop(str(uid), None)
        save_json(USER_STATES_FILE, states)
        await event.edit("🏠 القائمة الرئيسية", buttons=main_menu(is_admin))

# ================== الرسائل النصية ==================
@client.on(events.NewMessage)
async def msg(event):
    uid = event.sender_id
    states = load_json(USER_STATES_FILE, {})
    if str(uid) not in states:
        return

    state = states[str(uid)]
    text = event.text
    user = get_user(uid)

    # ===== إدخال ID الألعاب / الروابط =====
    if state["action"] in ["ff_id","pubg_id","social_link"]:
        price = state.get("price",0)
        if user["balance"] < price and not TEST_MODE:
            await event.respond("❌ رصيدك غير كافي")
            states.pop(str(uid))
            save_json(USER_STATES_FILE, states)
            return

        if not TEST_MODE:
            user["balance"] -= price
            user["spent"] += price
            save_user(uid, user)

        order = {
            "id": generate_id(),
            "uid": uid,
            "type": state["action"],
            "pack": state.get("pack", state.get("key","")),
            "info": text,
            "price": price,
            "status": "معلق",
            "test_mode": TEST_MODE,
            "start_time": state.get("start_time", time.time())
        }

        orders = load_json(ORDERS_FILE, [])
        orders.append(order)
        save_json(ORDERS_FILE, orders)

        tag = " 🧪 [اختبار]" if TEST_MODE else ""
        await client.send_message(
            ADMIN_ID,
            f"📢 طلب جديد{tag}\nID: {order['id']}\nالنوع: {order['type']}\nالقيمة: {order['price']}\nالمعرف: {text}",
        )

        await event.respond("✅ تم إرسال طلبك للإدارة")
        states.pop(str(uid))
        save_json(USER_STATES_FILE, states)

    # ===== بث جماعي =====
    elif state["action"] == "broadcast" and uid == ADMIN_ID:
        users = load_json(USERS_FILE, {})
        for u in users:
            try:
                await client.send_message(int(u), f"📢 إعلان:\n{text}")
            except:
                pass
        await event.respond("✅ تم البث")
        states.pop(str(uid))
        save_json(USER_STATES_FILE, states)

print("✅ Bot is running...")
client.run_until_disconnected()
