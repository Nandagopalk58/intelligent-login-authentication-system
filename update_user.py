from database import get_db

db = get_db()
cursor = db.cursor()

cursor.execute("""
UPDATE users
SET registered_ip = ?
WHERE username = ?
""", ("192.168.1.10", "alice"))

db.commit()
db.close()

print("Alice IP updated successfully")
