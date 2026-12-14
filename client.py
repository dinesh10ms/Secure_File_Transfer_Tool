import socket
import json
import struct
import hashlib
import sys
from pathlib import Path
from cryptography.fernet import Fernet

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5001
KEY_FILE = Path("secret.key")
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB demo limit


def load_key():
    if not KEY_FILE.exists():
        raise FileNotFoundError(
            "secret.key not found. Run generate_key.py first."
        )
    return KEY_FILE.read_bytes()


def send_message(sock, payload):
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def recv_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(min(65536, size - len(data)))
        if not chunk:
            raise ConnectionError("Server closed the connection.")
        data.extend(chunk)
    return bytes(data)


def recv_message(sock):
    header = recv_exact(sock, 4)
    size = struct.unpack("!I", header)[0]
    return recv_exact(sock, size)


def main():
    if len(sys.argv) < 2:
        print("Usage: python client.py <file_path> [server_ip]")
        return

    file_path = Path(sys.argv[1])

    if not file_path.is_file():
        print("File not found.")
        return

    if file_path.stat().st_size > MAX_FILE_SIZE:
        print("File is larger than the 50 MB demo limit.")
        return

    server_host = sys.argv[2] if len(sys.argv) >= 3 else SERVER_HOST

    key = load_key()
    cipher = Fernet(key)

    original_data = file_path.read_bytes()
    original_hash = hashlib.sha256(original_data).hexdigest()

    encrypted_data = cipher.encrypt(original_data)

    packet = {
        "filename": file_path.name,
        "sha256": original_hash,
        "encrypted_data": encrypted_data.hex(),
    }

    payload = json.dumps(packet).encode("utf-8")

    print(f"[CLIENT] File: {file_path.name}")
    print(f"[CLIENT] Original size: {len(original_data)} bytes")
    print("[CLIENT] Encrypting file...")
    print("[CLIENT] Connecting to server...")

    with socket.create_connection((server_host, SERVER_PORT), timeout=15) as sock:
        send_message(sock, payload)
        response = recv_message(sock).decode("utf-8", errors="replace")

    print(f"[SERVER] {response}")


if __name__ == "__main__":
    main()
