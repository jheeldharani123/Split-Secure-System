from cryptography.fernet import Fernet

def generate_key():
    key = Fernet.generate_key()
    with open("secret.key", "wb") as f:
        f.write(key)

def load_key():
    return open("secret.key", "rb").read()

try:
    key = load_key()
except:
    generate_key()
    key = load_key()

cipher = Fernet(key)
