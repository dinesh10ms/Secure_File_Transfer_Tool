import socket
import json
import struct
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

HOST = "0.0.0.0"
PORT = 5001
KEY_FILE = Path("secret.key")
RECEIVED_DIR = Path("received_files")
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB demo limit


def load_key():
    if not KEY_FILE.exists():
        raise FileNotFoundError(
            "secret.key not found. Run generate_key.py first and place the same key "
            "on both client and server."
        )
    return KEY_FILE.read_bytes()


def recv_exact(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(min(65536, size - len(data)))
        if not chunk:
            raise ConnectionError("Connection closed before all data was received.")
        data.extend(chunk)
    return bytes(data)


def recv_message(sock):
    header = recv_exact(sock, 4)
    size = struct.unpack("!I", header)[0]
    if size > MAX_FILE_SIZE + 1024 * 1024:
        raise ValueError("Incoming message is too large.")
    return recv_exact(sock, size)


def send_message(sock, payload):
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def safe_filename(name):
    # Keep only the filename component to prevent path traversal.
    return Path(name).name or "received_file.bin"


def main():
    RECEIVED_DIR.mkdir(exist_ok=True)
    key = load_key()
    cipher = Fernet(key)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)

        print(f"[SERVER] Listening on {HOST}:{PORT}")
        print("[SERVER] Waiting for a file...")

        while True:
            conn, addr = server.accept()
            with conn:
                print(f"[SERVER] Connection from {addr}")

                try:
                    payload = recv_message(conn)
                    packet = json.loads(payload.decode("utf-8"))

                    filename = safe_filename(packet["filename"])
                    encrypted_data = bytes.fromhex(packet["encrypted_data"])
                    expected_hash = packet["sha256"]

                    if len(encrypted_data) > MAX_FILE_SIZE * 2:
                        raise ValueError("Encrypted file exceeds demo size limit.")

                    # Decrypt only after receiving the complete encrypted payload.
                    decrypted_data = cipher.decrypt(encrypted_data)

                    import hashlib
                    actual_hash = hashlib.sha256(decrypted_data).hexdigest()

                    if actual_hash != expected_hash:
                        send_message(conn, b"ERROR: SHA-256 integrity verification failed.")
                        print("[SERVER] Integrity check failed.")
                        continue

                    output_path = RECEIVED_DIR / filename
                    output_path.write_bytes(decrypted_data)

                    send_message(conn, b"SUCCESS: File received, decrypted, and verified.")
                    print(f"[SERVER] Saved: {output_path}")
                    print(f"[SERVER] SHA-256 verified: {actual_hash}")

                except InvalidToken:
                    send_message(conn, b"ERROR: Decryption failed. Check the shared key.")
                    print("[SERVER] Decryption failed: invalid key or corrupted data.")
                except Exception as exc:
                    try:
                        send_message(conn, f"ERROR: {exc}".encode("utf-8"))
                    except Exception:
                        pass
                    print(f"[SERVER] Error: {exc}")


if __name__ == "__main__":
    main()
