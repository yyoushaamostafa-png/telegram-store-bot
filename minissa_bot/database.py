import sqlite3
from datetime import datetime

DB_NAME = "store.db"

def get_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    db = get_db()
    c = db.cursor()

    # جدول المستخدمين
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        balance INTEGER DEFAULT 0,
        spent INTEGER DEFAULT 0
    )
    """)

    # جدول الطلبات
    c.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        type TEXT,
        details TEXT,
        price INTEGER,
        status TEXT,
        created_at TEXT
    )
    """)

    # جدول الأرقام
    c.execute("""
    CREATE TABLE IF NOT EXISTS numbers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number TEXT UNIQUE,
        country TEXT,
        sold INTEGER DEFAULT 0
    )
    """)

    # جدول طلبات الإيداع
    c.execute("""
    CREATE TABLE IF NOT EXISTS deposits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount INTEGER,
        image_id TEXT,
        status TEXT,
        created_at TEXT
    )
    """)

    db.commit()
    db.close()

# ----------- دوال المستخدمين -----------
def get_user(user_id):
    db = get_db()
    c = db.cursor()
    c.execute("SELECT balance, spent FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        db.commit()
        balance, spent = 0, 0
    else:
        balance, spent = row
    db.close()
    return balance, spent

def update_balance(user_id, balance, spent):
    db = get_db()
    c = db.cursor()
    c.execute(
        "UPDATE users SET balance=?, spent=? WHERE user_id=?",
        (balance, spent, user_id)
    )
    db.commit()
    db.close()

# ----------- دوال الطلبات -----------
def add_order(user_id, type_, details, price, status="pending"):
    db = get_db()
    c = db.cursor()
    c.execute("""
        INSERT INTO orders (user_id, type, details, price, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (user_id, type_, details, price, status, datetime.now().isoformat()))
    db.commit()
    order_id = c.lastrowid
    db.close()
    return order_id

def update_order_status(order_id, status):
    db = get_db()
    c = db.cursor()
    c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    db.commit()
    db.close()

def get_user_orders(user_id):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT id, type, details, price, status
        FROM orders
        WHERE user_id=?
        ORDER BY id DESC
    """, (user_id,))
    rows = c.fetchall()
    db.close()
    return rows

# ----------- دوال الأرقام -----------
def add_number(number, country):
    db = get_db()
    c = db.cursor()
    try:
        c.execute(
            "INSERT INTO numbers (number, country) VALUES (?, ?)",
            (number, country)
        )
        db.commit()
    except sqlite3.IntegrityError:
        pass
    db.close()

def get_random_number(country):
    db = get_db()
    c = db.cursor()
    c.execute("""
        SELECT id, number FROM numbers
        WHERE country=? AND sold=0
        ORDER BY RANDOM()
        LIMIT 1
    """, (country,))
    row = c.fetchone()
    db.close()
    return row  # (id, number) أو None

def mark_number_sold(number_id):
    db = get_db()
    c = db.cursor()
    c.execute("UPDATE numbers SET sold=1 WHERE id=?", (number_id,))
    db.commit()
    db.close()

# ----------- دوال الإيداع -----------
def add_deposit(user_id, amount, image_id):
    db = get_db()
    c = db.cursor()
    c.execute("""
        INSERT INTO deposits (user_id, amount, image_id, status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, amount, image_id, "pending", datetime.now().isoformat()))
    db.commit()
    deposit_id = c.lastrowid
    db.close()
    return deposit_id

def update_deposit_status(deposit_id, status):
    db = get_db()
    c = db.cursor()
    c.execute(
        "UPDATE deposits SET status=? WHERE id=?",
        (status, deposit_id)
    )
    db.commit()
    db.close()
