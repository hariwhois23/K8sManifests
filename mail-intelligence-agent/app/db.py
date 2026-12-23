import sqlite3
from pathlib import Path
from . import config

def connect():
    Path(config.DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(config.DATABASE_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message_id TEXT UNIQUE NOT NULL,
            sender TEXT,
            subject TEXT,
            received_at TEXT,
            snippet TEXT,
            summary TEXT,
            category TEXT,
            priority TEXT,
            action_required INTEGER DEFAULT 0,
            deadline TEXT,
            key_points TEXT,
            processed_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """)
        db.commit()

def save_email(item):
    with connect() as db:
        db.execute("""
        INSERT OR IGNORE INTO emails
        (message_id,sender,subject,received_at,snippet,summary,category,
         priority,action_required,deadline,key_points)
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (
            item.get("message_id"), item.get("sender"), item.get("subject"),
            item.get("received_at"), item.get("snippet"), item.get("summary"),
            item.get("category"), item.get("priority"),
            1 if item.get("action_required") else 0, item.get("deadline"),
            item.get("key_points")
        ))
        db.commit()

def list_emails(limit=200):
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM emails ORDER BY received_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]

def stats():
    with connect() as db:
        total = db.execute("SELECT COUNT(*) FROM emails").fetchone()[0]
        urgent = db.execute("SELECT COUNT(*) FROM emails WHERE priority='urgent'").fetchone()[0]
        actions = db.execute("SELECT COUNT(*) FROM emails WHERE action_required=1").fetchone()[0]
        return {"processed": total, "urgent": urgent, "actions": actions}


def has_message(message_id):
    with connect() as db:
        return db.execute(
            "SELECT 1 FROM emails WHERE message_id=?", (message_id,)
        ).fetchone() is not None
