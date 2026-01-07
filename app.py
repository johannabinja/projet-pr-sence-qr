from flask import Flask, request, jsonify, g
import sqlite3
from pathlib import Path
import json

DB_PATH = Path(__file__).resolve().parent / 'presence.db'

app = Flask(__name__)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/api/session', methods=['POST','OPTIONS'])
def create_session():
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        return ('', 200)
    payload = request.get_json()
    if not payload:
        return jsonify({'error':'invalid payload'}), 400
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO sessions (course, session_num, code, close_time) VALUES (?,?,?,?)',
                (payload.get('c'), payload.get('s'), payload.get('k'), payload.get('t')))
    sid = cur.lastrowid
    qs = payload.get('q') or []
    for i, q in enumerate(qs):
        question = q.get('quest') or q.get('q') or ''
        answer = q.get('ans') or q.get('a') or ''
        cur.execute('INSERT INTO questions (session_id, position, question, answer) VALUES (?,?,?,?)',
                    (sid, i, question, answer))
    db.commit()
    return jsonify({'id': sid})

@app.route('/api/session/<int:sid>', methods=['GET'])
def get_session(sid):
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM sessions WHERE id=?', (sid,))
    s = cur.fetchone()
    if not s:
        return jsonify({'error':'not found'}), 404
    cur.execute('SELECT position, question, answer FROM questions WHERE session_id=? ORDER BY position', (sid,))
    qs = [dict(r) for r in cur.fetchall()]
    return jsonify({'id': s['id'], 'c': s['course'], 's': s['session_num'], 'k': s['code'], 't': s['close_time'], 'q': qs})

@app.route('/api/submit', methods=['POST','OPTIONS'])
def submit():
    if request.method == 'OPTIONS':
        return ('', 200)
    payload = request.get_json()
    sid = payload.get('session_id')
    email = payload.get('email')
    answers = payload.get('answers') or []
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT position, question, answer FROM questions WHERE session_id=? ORDER BY position', (sid,))
    qs = [dict(r) for r in cur.fetchall()]
    score = 0
    for i, q in enumerate(qs):
        correct = (q.get('answer') or '').strip().lower()
        resp = (answers[i] or '').strip().lower() if i < len(answers) else ''
        if resp and resp == correct:
            score += 1
    status = 'PRÉSENT' if score >= 2 else 'ABSENT'
    cur.execute('INSERT INTO submissions (session_id, email, score, max_score, status, details) VALUES (?,?,?,?,?,?)',
                (sid, email, score, len(qs), status, json.dumps({'answers': answers})))
    db.commit()
    return jsonify({'score': score, 'max': len(qs), 'status': status})

if __name__ == '__main__':
    # ensure DB exists
    if not DB_PATH.exists():
        import db_init
        db_init.init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response
