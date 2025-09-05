import sqlite3

DB_NAME = "securechat.db"

def init_db():
    conn = sqlite3.connect("chat_app.db")
    cursor = conn.cursor()

    # --- Ensure users table exists ---
   cursor.execute("""
   def init_db():
    conn = sqlite3.connect("chat_app.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            public_pass TEXT,
            private_pass TEXT
        )
    """)

    # Public chat table (✅ with sender column)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS public_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            message TEXT,
            timestamp TEXT
        )
    """)

    # Private chat table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS private_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT,
            receiver TEXT,
            message TEXT,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()

    print("✅ Database initialized & auto-updated")

# Run once at startup
if __name__ == "__main__":
    init_db()




