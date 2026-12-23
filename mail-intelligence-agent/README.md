# AI Mail Intelligence Agent

A read-only Gmail IMAP + local Ollama/Llama + FastAPI dashboard starter.

## 1. Requirements
- VPS with Python 3.11+ or Docker
- Gmail account with 2-Step Verification and an app password
- Ollama running locally, with a model pulled (example: `ollama pull llama3.1:8b`)

## 2. Configure
```bash
cp .env.example .env
nano .env
```
Set Gmail address, app password, Ollama model and a strong dashboard password.
If running with Docker and Ollama is on the VPS host, set:
`OLLAMA_URL=http://host.docker.internal:11434`
Make sure Ollama is not exposed publicly.

## 3. Run without Docker
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## 4. Run with Docker
```bash
docker compose up -d --build
docker compose logs -f
```
Open locally at `http://127.0.0.1:8000`. Put it behind an HTTPS reverse proxy (Caddy/Nginx) for remote access.

## 5. Gmail setup
Enable 2-Step Verification, create an app password in your Google Account security settings, and paste it into `.env`.
Google may not offer app passwords for some account types or security configurations. OAuth is preferable for a production deployment.
This app uses IMAP read-only mailbox selection and does not send, delete, archive, or mark messages read.

## 6. Important security notes
- Never commit `.env` or publish your app password.
- Restrict dashboard access with a strong password and HTTPS.
- Keep port 8000 bound to localhost; expose it only through an authenticated HTTPS reverse proxy/VPN.
- Email content is untrusted input. The prompt tells the model not to follow instructions embedded in messages, but local LLMs are not a security boundary. Do not let the model execute tools or commands.
- This starter stores summaries and snippets in SQLite. The database may contain private information; protect and back it up securely.
- First sync checks only the most recent `FETCH_LIMIT` messages. Increase carefully after testing.
- For a production setup, add OAuth, pagination, retention controls, structured logging, tests, and robust retry/error handling.
