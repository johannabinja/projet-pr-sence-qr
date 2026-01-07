import json
import urllib.request
import urllib.error
import sqlite3
import time

API = 'http://127.0.0.1:5000'

def post(path, data):
    req = urllib.request.Request(API+path, data=json.dumps(data).encode('utf-8'), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.load(resp)

def main():
    # 1) create a session
    payload = {
        'c':'TestCours', 's':'1', 'k':'0000', 't':'12:00',
        'q': [
            {'quest':'Q1','ans':'a1'},
            {'quest':'Q2','ans':'a2'},
            {'quest':'Q3','ans':'a3'}
        ]
    }
    print('Posting session to', API+'/api/session')
    sess = post('/api/session', payload)
    print('Session created:', sess)
    sid = sess.get('id')

    # 2) simulate a student submission
    sub = {'session_id': sid, 'email':'etudiant.test@ucbukavu.ac.cd', 'answers':['a1','wrong','a3']}
    print('Posting submission to', API+'/api/submit')
    res = post('/api/submit', sub)
    print('Submission result:', res)

    # 3) print recent DB rows
    print('\nDB recent rows:')
    conn = sqlite3.connect('presence.db')
    cur = conn.cursor()
    print('\nSessions:')
    for row in cur.execute('SELECT id,course,session_num,code,created_at FROM sessions ORDER BY id DESC LIMIT 5'):
        print(row)
    print('\nSubmissions:')
    for row in cur.execute('SELECT id,session_id,email,score,status,created_at FROM submissions ORDER BY id DESC LIMIT 5'):
        print(row)
    conn.close()

if __name__=='__main__':
    main()
