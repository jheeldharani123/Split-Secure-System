import tkinter as tk
from tkinter import messagebox

root = tk.Tk()
root.title("Test Window")

def show_msg():
    messagebox.showinfo("Hello", "Tkinter is working fine!")

tk.Button(root, text="Click Me", command=show_msg).pack(pady=20)

root.mainloop()
