from cryptography.fernet import Fernet
from pathlib import Path

KEY_FILE = Path("secret.key")

if KEY_FILE.exists():
    print("secret.key already exists. It was not overwritten.")
else:
    key = Fernet.generate_key()
    KEY_FILE.write_bytes(key)
    print("New encryption key generated: secret.key")