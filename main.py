import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import sqlite3

DB_NAME = "securechat.db"

# ==================== DATABASE INIT ====================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            public_pass TEXT,
            private_pass TEXT
        )
    """)
    # Ensure both password columns exist
    cursor.execute("PRAGMA table_info(users)")
    cols = [c[1] for c in cursor.fetchall()]
    if "public_pass" not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN public_pass TEXT")
    if "private_pass" not in cols:
        cursor.execute("ALTER TABLE users ADD COLUMN private_pass TEXT")

    # Public chat table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS public_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    # Private chat table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS private_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender TEXT NOT NULL,
            receiver TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ==================== GLOBALS ====================
current_user = None
contacts = ["Alice", "Bob", "Charlie", "David"]  # Demo contacts

LIGHT_BG = "#ECE5DD"
DARK_BG = "#2A2F32"

# ==================== DATABASE FUNCTIONS ====================
def save_public_message(sender, message, timestamp):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO public_messages (sender, message, timestamp) VALUES (?, ?, ?)",
                   (sender, message, timestamp))
    conn.commit()
    conn.close()

def load_public_messages():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT sender, message, timestamp FROM public_messages ORDER BY id ASC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def save_private_message(sender, receiver, message, timestamp):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO private_messages (sender, receiver, message, timestamp) VALUES (?, ?, ?, ?)",
                   (sender, receiver, message, timestamp))
    conn.commit()
    conn.close()

def load_private_messages(user1, user2):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sender, message, timestamp FROM private_messages
        WHERE (sender=? AND receiver=?) OR (sender=? AND receiver=?)
        ORDER BY id ASC
    """, (user1, user2, user2, user1))
    rows = cursor.fetchall()
    conn.close()
    return rows

# ==================== PUBLIC CHAT DASHBOARD ====================
def toggle_theme(win, chat_box):
    if chat_box.cget("bg") == LIGHT_BG:
        chat_box.config(bg=DARK_BG, fg="white")
        win.config(bg=DARK_BG)
    else:
        chat_box.config(bg=LIGHT_BG, fg="black")
        win.config(bg=LIGHT_BG)

def open_public_dashboard():
    dashboard = tk.Toplevel(root)
    dashboard.title("Public Chat - WhatsApp Style")
    dashboard.geometry("900x600")
    dashboard.configure(bg=LIGHT_BG)

    # ---------- Sidebar ----------
    sidebar = tk.Frame(dashboard, width=250, bg="#075E54")
    sidebar.pack(side=tk.LEFT, fill=tk.Y)

    header = tk.Frame(sidebar, bg="#128C7E", height=60)
    header.pack(fill=tk.X)
    header.pack_propagate(False)
    tk.Label(header, text=f"{current_user}", font=("Arial", 14, "bold"),
             bg="#128C7E", fg="white").pack(anchor="w", padx=10, pady=10)

    search_frame = tk.Frame(sidebar, bg="#075E54")
    search_frame.pack(fill=tk.X, pady=5)
    search_entry = tk.Entry(search_frame, font=("Arial", 12))
    search_entry.pack(padx=10, pady=5, fill=tk.X)

    list_frame = tk.Frame(sidebar, bg="#075E54")
    list_frame.pack(fill=tk.BOTH, expand=True)

    tk.Label(list_frame, text="Public Room", font=("Arial", 12, "bold"),
             bg="#075E54", fg="white").pack(anchor="w", padx=10, pady=5)

    # ---------- Main Chat Area ----------
    main_frame = tk.Frame(dashboard, bg=LIGHT_BG)
    main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    top_bar = tk.Frame(main_frame, bg="#128C7E", height=50)
    top_bar.pack(fill=tk.X)
    tk.Label(top_bar, text="Public Room", font=("Arial", 14, "bold"),
             bg="#128C7E", fg="white").pack(side=tk.LEFT, padx=10)

    chat_box = tk.Text(main_frame, wrap=tk.WORD, state=tk.DISABLED,
                       bg=LIGHT_BG, font=("Arial", 12))
    toggle_btn = tk.Button(top_bar, text="🌙",
                           command=lambda: toggle_theme(dashboard, chat_box))
    toggle_btn.pack(side=tk.RIGHT, padx=10)

    chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    entry_frame = tk.Frame(main_frame, bg="#FFFFFF")
    entry_frame.pack(fill=tk.X)
    msg_entry = tk.Entry(entry_frame, font=("Arial", 12))
    msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=10)

    typing_label = tk.Label(entry_frame, text="", fg="green")
    typing_label.pack(side=tk.LEFT)

    def on_typing(event):
        typing_label.config(text="Typing...")
        dashboard.after(2000, lambda: typing_label.config(text=""))

    msg_entry.bind("<Key>", on_typing)

    def send_public_message():
        msg = msg_entry.get().strip()
        if msg:
            timestamp = datetime.now().strftime("%H:%M")
            save_public_message(current_user, msg, timestamp)
            update_chat_box()
            msg_entry.delete(0, tk.END)

    def update_chat_box():
        chat_box.config(state=tk.NORMAL)
        chat_box.delete(1.0, tk.END)
        for sender, msg, timestamp in load_public_messages():
            chat_box.insert(tk.END, f"{sender}: {msg}\n{timestamp}\n\n")
        chat_box.config(state=tk.DISABLED)
        chat_box.see(tk.END)

    tk.Button(entry_frame, text="Send", bg="#25D366", fg="white",
              font=("Arial", 12), width=8, command=send_public_message).pack(side=tk.RIGHT, padx=10, pady=10)

    update_chat_box()

# ==================== PRIVATE CHAT ====================
def open_private_chat():
    private_win = tk.Toplevel(root)
    private_win.title("Private Chat - WhatsApp Style")
    private_win.geometry("900x600")
    private_win.configure(bg=LIGHT_BG)

    # ---------- Sidebar ----------
    sidebar = tk.Frame(private_win, width=250, bg="#075E54")
    sidebar.pack(side=tk.LEFT, fill=tk.Y)

    header = tk.Frame(sidebar, bg="#128C7E", height=60)
    header.pack(fill=tk.X)
    header.pack_propagate(False)
    tk.Label(header, text=f"{current_user}", font=("Arial", 14, "bold"),
             bg="#128C7E", fg="white").pack(anchor="w", padx=10, pady=10)

    tk.Label(sidebar, text="Contacts", font=("Arial", 12, "bold"),
             bg="#075E54", fg="white").pack(anchor="w", padx=10, pady=5)

    list_frame = tk.Frame(sidebar, bg="#075E54")
    list_frame.pack(fill=tk.BOTH, expand=True)

    # ---------- Main Chat Placeholder ----------
    main_frame = tk.Frame(private_win, bg=LIGHT_BG)
    main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    chat_label = tk.Label(main_frame, text="Select a contact to start chatting",
                          font=("Arial", 14), bg=LIGHT_BG, fg="gray")
    chat_label.pack(expand=True)

    # ---------------- DM Window ----------------
    def open_dm(friend):
        chat_label.destroy()
        for widget in main_frame.winfo_children():
            widget.destroy()

        top_bar = tk.Frame(main_frame, bg="#128C7E", height=50)
        top_bar.pack(fill=tk.X)
        tk.Label(top_bar, text=f"Chat with {friend}", font=("Arial", 14, "bold"),
                 bg="#128C7E", fg="white").pack(side=tk.LEFT, padx=10)

        chat_box = tk.Text(main_frame, wrap=tk.WORD, state=tk.DISABLED,
                           bg=LIGHT_BG, font=("Arial", 12))
        chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        entry_frame = tk.Frame(main_frame, bg="#FFFFFF")
        entry_frame.pack(fill=tk.X)
        msg_entry = tk.Entry(entry_frame, font=("Arial", 12))
        msg_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=10)

        def send_private_message():
            msg = msg_entry.get().strip()
            if msg:
                timestamp = datetime.now().strftime("%H:%M")
                save_private_message(current_user, friend, msg, timestamp)
                update_chat_box()
                msg_entry.delete(0, tk.END)

        def update_chat_box():
            chat_box.config(state=tk.NORMAL)
            chat_box.delete(1.0, tk.END)
            for sender, msg, timestamp in load_private_messages(current_user, friend):
                chat_box.insert(tk.END, f"{sender}: {msg}\n{timestamp}\n\n")
            chat_box.config(state=tk.DISABLED)
            chat_box.see(tk.END)

        tk.Button(entry_frame, text="Send", bg="#25D366", fg="white",
                  font=("Arial", 12), width=8, command=send_private_message).pack(side=tk.RIGHT, padx=10, pady=10)

        update_chat_box()

    # Add contact buttons
    for friend in contacts:
        tk.Button(list_frame, text=friend, width=25, anchor="w",
                  bg="#128C7E", fg="white", command=lambda f=friend: open_dm(f)).pack(padx=10, pady=2)

# ==================== REGISTER ====================
def do_register(username, public_pass, private_pass):
    if not username or not public_pass or not private_pass:
        messagebox.showerror("Error", "All fields are required!")
        return
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, public_pass, private_pass) VALUES (?, ?, ?)",
                       (username, public_pass, private_pass))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Registration complete! You can now login.")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Username already exists!")

def open_register_screen():
    reg_win = tk.Toplevel(root)
    reg_win.title("Register")
    reg_win.geometry("350x300")

    tk.Label(reg_win, text="Username").pack(pady=5)
    username_entry = tk.Entry(reg_win)
    username_entry.pack(pady=5)

    tk.Label(reg_win, text="Public Password").pack(pady=5)
    pub_entry = tk.Entry(reg_win, show="*")
    pub_entry.pack(pady=5)

    tk.Label(reg_win, text="Private Password").pack(pady=5)
    priv_entry = tk.Entry(reg_win, show="*")
    priv_entry.pack(pady=5)

    tk.Button(reg_win, text="Register",
              command=lambda: do_register(username_entry.get(),
                                          pub_entry.get(),
                                          priv_entry.get())).pack(pady=20)

# ==================== LOGIN ====================
def do_login(username, password):
    global current_user
    if not username or not password:
        messagebox.showerror("Error", "Enter both username and password")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT public_pass, private_pass FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        messagebox.showerror("Error", "User not found!")
        return

    public_pass, private_pass = row
    current_user = username

    if password == public_pass:
        open_public_dashboard()
    elif password == private_pass:
        open_private_chat()
    else:
        messagebox.showerror("Error", "Invalid password!")

# ==================== MAIN LOGIN SCREEN ====================
root = tk.Tk()
root.title("SecureChat Login")
root.geometry("400x300")

tk.Label(root, text="Username:").pack(pady=5)
username_entry = tk.Entry(root)
username_entry.pack(pady=5)

tk.Label(root, text="Password:").pack(pady=5)
password_entry = tk.Entry(root, show="*")
password_entry.pack(pady=5)

tk.Button(root, text="Login", command=lambda: do_login(username_entry.get(),
                                                      password_entry.get())).pack(pady=10)
tk.Button(root, text="Register", command=open_register_screen).pack(pady=10)

root.mainloop()
