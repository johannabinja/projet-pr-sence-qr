import sqlite3, json

def main():
    conn = sqlite3.connect('presence.db')
    cur = conn.cursor()
    cur.execute("INSERT INTO sessions (course,session_num,code,close_time) VALUES (?,?,?,?)", ('DirectTest', '1','9999','23:59'))
    sid = cur.lastrowid
    qs = [('Q1','a1'),('Q2','a2'),('Q3','a3')]
    for i,(q,a) in enumerate(qs):
        cur.execute("INSERT INTO questions (session_id,position,question,answer) VALUES (?,?,?,?)", (sid,i,q,a))
    conn.commit()
    cur.execute("INSERT INTO submissions (session_id,email,score,max_score,status,details) VALUES (?,?,?,?,?,?)", (sid,'direct.test@ucbukavu.ac.cd',2,3,'PRÉSENT', json.dumps({'answers':['a1','wrong','a3']})))
    conn.commit()
    print('Inserted session id', sid)
    print('\nRecent sessions:')
    for row in cur.execute("SELECT id,course,session_num,code,created_at FROM sessions ORDER BY id DESC LIMIT 5"):
        print(row)
    print('\nRecent submissions:')
    for row in cur.execute("SELECT id,session_id,email,score,status,created_at FROM submissions ORDER BY id DESC LIMIT 5"):
        print(row)
    conn.close()

if __name__=='__main__':
    main()
