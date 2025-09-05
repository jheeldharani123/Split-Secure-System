import os
import sqlite3

# Delete existing databases
databases = ["users.db", "chat.db", "splitsecure.db"]
for db in databases:
    if os.path.exists(db):
        os.remove(db)
        print(f"🗑️ Deleted {db}")

# Delete encryption key to start fresh
if os.path.exists("secret.key"):
    os.remove("secret.key")
    print("🗑️ Deleted secret.key")

print("✅ Database reset complete. Run your app again to create fresh tables.")
