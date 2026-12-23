import sqlite3

DB = "auth.db"

def verify_user(username, password):
    """
    Verify username & password. Returns user dict if correct, else None
    """
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
    row = c.fetchone()
    conn.close()

    if row:
        return dict(row)
    else:
        return None