import sqlite3

DB = "auth.db"

conn = sqlite3.connect(DB)
c = conn.cursor()

# -------------------------------
# USERS TABLE
# -------------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT NOT NULL,
    email TEXT NOT NULL,
    registered_ip TEXT,
    registered_device TEXT,
    registered_location TEXT,
    role TEXT NOT NULL,
    last_login TEXT,
    otp TEXT
)
""")

# -------------------------------
# LOGS TABLE
# -------------------------------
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

# -------------------------------
# VAULT TABLE (for user uploads)
# -------------------------------
c.execute("""
CREATE TABLE IF NOT EXISTS vault (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    filename TEXT NOT NULL
)
""")

# -------------------------------
# PRESET USERS
# -------------------------------
users = [
    ("admin", "admin123", "nandagopalk07@gmail.com", "127.0.0.1", "Windows", "India", "admin", "", ""),
    ("nandu", "nandu123", "nandunandanan58@gmail.com", "127.0.0.1", "Windows", "India", "user", "", ""),
    ("alice", "yesbob", "nandagopalk07@gmail.com", "192.1", "Windows", "Canada", "user", "", ""),
    ("bob", "noalice123", "bob@gmail.com", "127.0.0.1", "Windows", "India", "user", "", "")
]

for u in users:
    c.execute("""
    INSERT OR REPLACE INTO users 
    (username, password, email, registered_ip, registered_device, registered_location, role, last_login, otp)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, u)

conn.commit()
conn.close()

print("Database initialized successfully!")