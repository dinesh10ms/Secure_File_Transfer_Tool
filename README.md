# Secure_File_Transfer_Tool

A beginner-friendly cybersecurity internship project that securely transfers files between a client and server.

## Features

- File transfer over TCP sockets
- Fernet authenticated encryption
- SHA-256 integrity verification
- Basic file-size validation
- Filename sanitization to reduce path traversal risk
- Client/server architecture
- GitHub-ready project structure

## Technologies

- Python 3
- Socket programming
- Cryptography/Fernet
- SHA-256
- JSON
- Git/GitHub

## Project Structure

```text
Secure-File-Transfer-Tool/
├── client.py
├── server.py
├── generate_key.py
├── requirements.txt
├── .gitignore
├── README.md
└── received_files/
```

`secret.key` is intentionally not included in Git because it is sensitive.

## Installation

1. Install Python 3.10+.
2. Create a virtual environment if desired.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Generate the encryption key:

```bash
python generate_key.py
```

For this internship demo, the same key must be available to both client and server. Do not publish the key.

## Run the Server

On the receiving machine:

```bash
python server.py
```

The server listens on TCP port `5001`.

## Send a File

On the client machine:

```bash
python client.py sample.txt SERVER_IP
```

For a local test using one computer:

```bash
python client.py sample.txt 127.0.0.1
```

The decrypted file will appear in:

```text
received_files/
```

## How Security Works

1. The client reads the selected file.
2. SHA-256 is calculated for integrity verification.
3. The file is encrypted using Fernet.
4. The encrypted data and metadata are sent over TCP.
5. The server decrypts the data.
6. The server calculates SHA-256 again.
7. The two hashes are compared.
8. The file is saved only after successful verification.

## Important Security Note

This is an educational internship project. It uses a pre-shared encryption key and does not implement a full production-grade key exchange, certificate infrastructure, authentication system, access control, or TLS configuration.

Use it only on systems and networks you own or have permission to test.

## Suggested Improvements

- TLS certificates
- User authentication
- Public-key key exchange
- Chunked streaming for large files
- Transfer logging
- File metadata database
- Multi-user support
- Progress bar
- GUI using Tkinter
- Digital signatures
