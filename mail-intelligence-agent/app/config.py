import os
from dotenv import load_dotenv

load_dotenv()

def get(name, default=None):
    return os.getenv(name, default)

GMAIL_ADDRESS = get("GMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD = get("GMAIL_APP_PASSWORD", "").replace(" ", "")
IMAP_HOST = get("IMAP_HOST", "imap.gmail.com")
IMAP_FOLDER = get("IMAP_FOLDER", "INBOX")
OLLAMA_URL = get("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = get("OLLAMA_MODEL", "llama3.1:8b")
DATABASE_PATH = get("DATABASE_PATH", "./data/mail_agent.db")
POLL_MINUTES = int(get("POLL_MINUTES", "10"))
FETCH_LIMIT = int(get("FETCH_LIMIT", "30"))
DASHBOARD_USER = get("DASHBOARD_USER", "admin")
DASHBOARD_PASSWORD = get("DASHBOARD_PASSWORD", "")
