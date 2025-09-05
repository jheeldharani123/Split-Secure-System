import sqlite3

DB_NAME = "users.db"

conn = sqlite3.connect(DB_NAME)
cur = conn.cursor()

print("Dropping old 'users' table if it exists...")
cur.execute("DROP TABLE IF EXISTS users;")

print("Creating new 'users' table with correct schema...")
cur.execute("""
CREATE TABLE users (
    username TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    screen_type TEXT NOT NULL CHECK(screen_type IN ('public','private'))
);
""")

conn.commit()
conn.close()

print("✅ Users table has been reset successfully.")
