import os

DATABASE = os.getenv("DATABASE", "loja.db")
HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "5000"))
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN")
ALLOW_DB_RESET = os.getenv("ALLOW_DB_RESET") == "1"
MAX_CONTENT_LENGTH = 256 * 1024
