"""
api.py
All application logic and database operations using MySQL.
Console layer must call functions from this module only.
Admin registration via console is disabled (Option B). A default admin is seeded on DB creation.
"""

import hashlib
import matplotlib.pyplot as plt
from pathlib import Path
from database import get_connection, init_db

# Ensure DB exists & seeded
init_db()

CHARTS_DIR = Path("charts")
CHARTS_DIR.mkdir(exist_ok=True)

# -----------------------
# Hash helper
# -----------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

# -----------------------
# Admin authentication
# -----------------------
def login_admin(username: str, password: str):
    pwd_hash = hash_password(password)
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT admin_id, password_hash FROM admins WHERE username = %s", (username,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return False, None, "Admin username not found."
    if row["password_hash"] != pwd_hash:
        return False, None, "Incorrect admin password."
    return True, row["admin_id"], "Admin login successful."

# -----------------------
# User authentication (normal users)
# -----------------------
def register_user(username: str, password: str):
    pwd_hash = hash_password(password)
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)", (username, pwd_hash))
        conn.commit()
        return True, "Registration successful."
    except Exception as e:
        if "Duplicate" in str(e) or "UNIQUE" in str(e):
            return False, "Username already exists."
        return False, f"Registration error: {e}"
    finally:
        conn.close()

def login_user(username: str, password: str):
    pwd_hash = hash_password(password)
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT user_id, password_hash FROM users WHERE username = %s", (username,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return False, None, "Username not found."
    if row["password_hash"] != pwd_hash:
        return False, None, "Incorrect password."
    return True, row["user_id"], "Login successful."

# -----------------------
# Admin user management
# -----------------------
def admin_add_user(username: str, password: str):
    return register_user(username, password)

def admin_update_user(user_id: int, new_username: str):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("UPDATE users SET username = %s WHERE user_id = %s", (new_username, user_id))
        conn.commit()
        if cur.rowcount == 0:
            return False, "User not found."
        return True, "User updated."
    except Exception as e:
        if "Duplicate" in str(e) or "UNIQUE" in str(e):
            return False, "Username already taken."
        return False, f"Update error: {e}"
    finally:
        conn.close()

def admin_delete_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
    conn.commit()
    count = cur.rowcount
    conn.close()
    if count:
        return True, "User deleted."
    return False, "User not found."

def admin_list_users():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT user_id, username FROM users ORDER BY user_id")
    rows = cur.fetchall()
    conn.close()
    return [{"user_id": r["user_id"], "username": r["username"]} for r in rows]

# -----------------------
# User profile functions
# -----------------------
def get_user_details(user_id: int):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT user_id, username FROM users WHERE user_id = %s", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {"user_id": row["user_id"], "username": row["username"]}
    return None

def update_username(user_id: int, new_username: str):
    return admin_update_user(user_id, new_username)

# -----------------------
# Settings (global rates)
# -----------------------
def set_gold_rate(value: float):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE settings SET gold_rate = %s WHERE id = 1", (value,))
    conn.commit()
    conn.close()
    return True, "Gold rate updated."

def set_silver_rate(value: float):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE settings SET silver_rate = %s WHERE id = 1", (value,))
    conn.commit()
    conn.close()
    return True, "Silver rate updated."

def get_rates():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT gold_rate, silver_rate FROM settings WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    if row:
        return {"gold_rate": float(row["gold_rate"]), "silver_rate": float(row["silver_rate"])}
    return {"gold_rate": 0.0, "silver_rate": 0.0}

# -----------------------
# Assets CRUD
# -----------------------
def add_or_update_assets(user_id: int, gold: float, silver: float, cash: float, business: float, savings: float):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT asset_id FROM assets WHERE user_id = %s", (user_id,))
    exists = cur.fetchone() is not None
    try:
        if exists:
            cur.execute("""
                UPDATE assets
                SET gold = %s, silver = %s, cash = %s, business = %s, savings = %s
                WHERE user_id = %s
            """, (gold, silver, cash, business, savings, user_id))
            conn.commit()
            return True, "Assets updated."
        else:
            cur.execute("""
                INSERT INTO assets (user_id, gold, silver, cash, business, savings)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (user_id, gold, silver, cash, business, savings))
            conn.commit()
            return True, "Assets added."
    except Exception as e:
        return False, f"Assets error: {e}"
    finally:
        conn.close()

def get_assets(user_id: int):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT gold, silver, cash, business, savings FROM assets WHERE user_id = %s", (user_id,))
    row = cur.fetchone()
    conn.close()
    if row:
        return {k: float(row[k]) for k in row.keys()}
    return None

def delete_assets(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM assets WHERE user_id = %s", (user_id,))
    conn.commit()
    count = cur.rowcount
    conn.close()
    if count:
        return True, "Assets deleted."
    return False, "No assets found."

# -----------------------
# Zakat calculation
# -----------------------
def calculate_zakat(user_id: int):
    data = get_assets(user_id)
    if data is None:
        return None, "Assets not found for this user."

    rates = get_rates()
    gold_rate = rates["gold_rate"]
    silver_rate = rates["silver_rate"]

    gold_value = data["gold"] * gold_rate
    silver_value = data["silver"] * silver_rate
    cash = data["cash"]
    business = data["business"]
    savings = data["savings"]

    total_assets = gold_value + silver_value + cash + business + savings
    nisab_gold_standard = 85 * gold_rate
    zakat_due = total_assets * 0.025 if total_assets >= nisab_gold_standard else 0.0

    return ({
        "gold_value": gold_value,
        "silver_value": silver_value,
        "cash": cash,
        "business": business,
        "savings": savings,
        "total_assets": total_assets,
        "nisab": nisab_gold_standard,
        "zakat_due": zakat_due,
        "gold_rate": gold_rate,
        "silver_rate": silver_rate
    }, "Calculation successful.")

# -----------------------
# Chart generation
# -----------------------
def generate_zakat_chart(user_id: int):
    calc, msg = calculate_zakat(user_id)
    if calc is None:
        return None, msg

    labels = ["Gold", "Silver", "Cash", "Business", "Savings", "Zakat"]
    values = [
        calc["gold_value"],
        calc["silver_value"],
        calc["cash"],
        calc["business"],
        calc["savings"],
        calc["zakat_due"]
    ]

    if sum(values) == 0:
        labels = ["No assets / Zakat"]
        values = [1]

    plt.figure(figsize=(6, 6))
    plt.pie(values, labels=labels, autopct="%1.1f%%")
    username = get_user_details(user_id)["username"]
    plt.title(f"Zakat Breakdown - {username} (ID: {user_id})")

    filename = CHARTS_DIR / f"zakat_{user_id}.png"
    plt.savefig(filename)
    plt.close()
    return str(filename), "Chart generated."

# -----------------------
# Admin convenience: view all assets
# -----------------------
def admin_list_all_assets():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""
    SELECT a.asset_id, a.user_id, u.username, a.gold, a.silver, a.cash, a.business, a.savings
    FROM assets a
    JOIN users u ON u.user_id = a.user_id
    ORDER BY a.user_id
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
