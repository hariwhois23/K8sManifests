from .mail import fetch_recent
from .llm import analyze
from .db import save_email, has_message

def run_once():
    processed = 0
    skipped = 0
    for item in fetch_recent():
        if has_message(item["message_id"]):
            skipped += 1
            continue
        result = analyze(item)
        item.update(result)
        item["snippet"] = item.pop("body", "")[:350]
        save_email(item)
        processed += 1
    return {"processed": processed, "skipped": skipped}
