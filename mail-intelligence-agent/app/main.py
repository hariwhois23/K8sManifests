import json
import secrets
from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from apscheduler.schedulers.background import BackgroundScheduler
from . import config
from .db import init_db, list_emails, stats
from .llm import create_briefing
from .worker import run_once

app = FastAPI(title="AI Mail Intelligence")
security = HTTPBasic()
scheduler = BackgroundScheduler()

def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    user_ok = secrets.compare_digest(credentials.username, config.DASHBOARD_USER)
    pass_ok = secrets.compare_digest(credentials.password, config.DASHBOARD_PASSWORD)
    if not (user_ok and pass_ok):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Authentication required",
                            headers={"WWW-Authenticate": "Basic"})
    return credentials.username

@app.on_event("startup")
def startup():
    init_db()
    if config.POLL_MINUTES > 0:
        scheduler.add_job(run_once, "interval", minutes=config.POLL_MINUTES,
                          id="mail-poll", replace_existing=True, max_instances=1)
        scheduler.start()

@app.on_event("shutdown")
def shutdown():
    if scheduler.running:
        scheduler.shutdown()

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, user=Depends(authenticate)):
    from pathlib import Path
    html = (Path(__file__).parent / "templates" / "index.html").read_text()
    return HTMLResponse(html)

@app.get("/api/summary")
def summary(user=Depends(authenticate)):
    return {"stats": stats(), "emails": list_emails()}

@app.post("/api/sync")
def sync(user=Depends(authenticate)):
    try:
        result = run_once()
        return {**result, "message": "Sync completed"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@app.get("/api/briefing")
def briefing(user=Depends(authenticate)):
    try:
        emails = list_emails(40)
        if not emails:
            return {"briefing": "No emails have been processed yet."}
        return {"briefing": create_briefing(emails)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
