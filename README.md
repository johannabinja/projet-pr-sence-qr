# Presence App - Local server (SQLite) integration

This workspace contains a small static teacher/student presence app. I added a lightweight Flask API and SQLite schema to persist sessions and submissions centrally, and updated the client to use the API when available.

Quick start (Windows):

1. Create a virtualenv (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Initialize the database (creates `presence.db`):

```powershell
python db_init.py
```

3. Run the server:

```powershell
python app.py
# Server listens on http://0.0.0.0:5000
```

4. In another terminal, run a static server to serve the frontend files (or open `index.html` via a local HTTP server):

```powershell
# from the project root
python -m http.server 8000
# open http://localhost:8000/index.html in your browser
```

Behavior changes
- When you click "Lancer la Présence", the teacher client will try to POST the session to `POST /api/session`. If successful, the generated QR contains only `etudiants.html?sid=<id>` (very small). If the server is unreachable, the client falls back to embedding compressed session payload in the QR.
- Student page (`etudiants.html`) will fetch session data when `sid` is present and submit to `/api/submit` when available, otherwise it uses localStorage as before.

Files added
- `app.py` — Flask API server
- `db_init.py` — creates `presence.db` and tables
- `requirements.txt` — Python deps
- `presence.db` — created after running `db_init.py` (not included)

If you want, I can further secure endpoints, add simple auth, or migrate localStorage read/writes to always use the server.