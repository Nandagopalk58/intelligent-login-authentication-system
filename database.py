import sqlite3

DB_NAME = "auth.db"


# ==============================
# DATABASE CONNECTION
# ==============================
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # 🔥 Allows dictionary-style access
    return conn


# ==============================
# INITIALIZE DATABASE
# ==============================
def init_db():
    conn = get_db()
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password TEXT,
            role TEXT,
            email TEXT,
            otp TEXT
        )
    """)

    # Logs table
    c.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            ip TEXT,
            device TEXT,
            location TEXT,
            risk INTEGER,
            status TEXT
        )
    """)

    # Vault table
    c.execute("""
        CREATE TABLE IF NOT EXISTS vault (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            filename TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==============================
# LOG LOGIN ATTEMPTS
# ==============================
def log_attempt(username, ip, device, location, risk, status):
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        INSERT INTO logs (username, ip, device, location, risk, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, ip, device, location, risk, status))
    conn.commit()
    conn.close()