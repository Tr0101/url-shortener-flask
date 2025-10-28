# URL Shortener (Flask)

A clean and simple URL shortener service built with Flask + SQLite + SQLAlchemy,
featuring QR code generation, click tracking, basic dashboard, and a tiny JSON API.

## Quickstart

```bash
# 1) Create & activate venv (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# or Linux/macOS
python3 -m venv .venv
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) Set (optional) envs
# echo SECRET_KEY="change-me" >> .env
# echo BASE_DOMAIN="http://localhost:5000" >> .env

# 4) Run app
python app.py
# then open http://localhost:5000
```

If you see DB errors, run:
```bash
flask --app app.py init-db
```

## API

### POST /api/shorten
Body (JSON):
```json
{ "url": "https://example.com/very-long-article", "custom_alias": "mycool", "expires_in": "7" }
```
Response:
```json
{ "ok": true, "short_url": "http://localhost:5000/mycool", "code": "mycool" }
```

### GET /api/stats/<code>
Returns JSON stats: original_url, created_at, expires_at, clicks.

## Notes
- QR images are saved under `static/qr_codes/`
- To customize rate limits, set `RATELIMIT_DEFAULT` in `config.py` or env var `RATELIMIT_DEFAULT`.
- No authentication is included by default (keep it simple for coursework). Add Flask-Login if needed.
