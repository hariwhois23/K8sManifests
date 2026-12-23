import imaplib
import email
from email.header import decode_header
from email.utils import parsedate_to_datetime
from bs4 import BeautifulSoup
from . import config

def decode(value):
    if not value:
        return ""
    parts = decode_header(value)
    output = []
    for part, enc in parts:
        if isinstance(part, bytes):
            output.append(part.decode(enc or "utf-8", errors="replace"))
        else:
            output.append(part)
    return "".join(output)

def extract_body(message):
    plain = []
    html = []
    parts = message.walk() if message.is_multipart() else [message]
    for part in parts:
        if part.get_content_disposition() == "attachment":
            continue
        ctype = part.get_content_type()
        if ctype not in ("text/plain", "text/html"):
            continue
        payload = part.get_payload(decode=True)
        if not payload:
            continue
        charset = part.get_content_charset() or "utf-8"
        text = payload.decode(charset, errors="replace")
        if ctype == "text/plain":
            plain.append(text)
        else:
            html.append(BeautifulSoup(text, "html.parser").get_text(" ", strip=True))
    body = "\n".join(plain) if plain else "\n".join(html)
    return " ".join(body.split())[:18000]

def fetch_recent(limit=None):
    if not config.GMAIL_ADDRESS or not config.GMAIL_APP_PASSWORD:
        raise RuntimeError("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
    limit = limit or config.FETCH_LIMIT
    mailbox = imaplib.IMAP4_SSL(config.IMAP_HOST)
    try:
        mailbox.login(config.GMAIL_ADDRESS, config.GMAIL_APP_PASSWORD)
        status, _ = mailbox.select(config.IMAP_FOLDER, readonly=True)
        if status != "OK":
            raise RuntimeError(f"Could not open IMAP folder: {config.IMAP_FOLDER}")
        status, data = mailbox.search(None, "ALL")
        if status != "OK":
            return []
        ids = data[0].split()[-limit:]
        results = []
        for uid in reversed(ids):
            status, fetched = mailbox.fetch(uid, "(RFC822)")
            if status != "OK" or not fetched or not fetched[0]:
                continue
            raw = fetched[0][1]
            msg = email.message_from_bytes(raw)
            message_id = (msg.get("Message-ID") or f"imap-{uid.decode()}").strip()
            try:
                received = parsedate_to_datetime(msg.get("Date")).isoformat()
            except Exception:
                received = msg.get("Date", "")
            results.append({
                "message_id": message_id,
                "sender": decode(msg.get("From")),
                "subject": decode(msg.get("Subject")) or "(No subject)",
                "received_at": received,
                "body": extract_body(msg)
            })
        return results
    finally:
        try:
            mailbox.logout()
        except Exception:
            pass
