import sqlite3

conn = sqlite3.connect("securechat.db")
cursor = conn.cursor()

# Add new columns if they don't exist
try:
    cursor.execute("ALTER TABLE users ADD COLUMN public_pass TEXT")
except:
    print("public_pass already exists")

try:
    cursor.execute("ALTER TABLE users ADD COLUMN private_pass TEXT")
except:
    print("private_pass already exists")

conn.commit()
conn.close()
print("✅ Columns added successfully")
