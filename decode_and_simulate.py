from lzstring import LZString
import urllib.parse
import json

# Paste the data param here (from last test_qr_flow output)
data_param = "N4IglgJiBcAECMAmAzAFgKwBpYgMYxwFEAPAUwFsAHAG1IGEB7AVwCcBnEbEDuEeTnAGsCIAAzjRAkABcRSaOKkBHAgG1QSpqTazeARXixixk6bPmLlq9Zu279h46fOXrt+4+ev3n77-+AwKDgkNCw8IjXKQBDADseHABBQwBPNPSMzKzsnNy8-ILCouKS0rLyvJAAX2wNLR0RPUQjSNa29o7Oru6e3r7+gcGh4YiY+JFE5orpmdm5+YXFgurakE1tXRw9ZBaRvf2Dw6Pjk9Oz84vDsYSQRJ2lh8en55fS6oBdKqA"

lz = LZString()
try:
    json_text = lz.decompressFromEncodedURIComponent(data_param)
    session = json.loads(json_text)
except Exception as e:
    # fallback: base64 URL-safe
    import base64
    b64 = data_param.replace('-', '+').replace('_', '/')
    while len(b64) % 4:
        b64 += '='
    json_text = base64.b64decode(b64).decode('utf-8')
    session = json.loads(json_text)

print('Decoded session object:')
print(json.dumps(session, ensure_ascii=False, indent=2))

# Simulate a student submission
student_email = 'prenom.nom@ucbukavu.ac.cd'
# For test: answer correctly to first two questions, wrong on third
answers = [session['q'][0].get('quest','')[:10], session['q'][1].get('quest','')[:10], 'wrong']

# Compute score comparing to stored answers (keys may be ans / a)
def get_correct_ans(qitem):
    return qitem.get('ans') or qitem.get('a') or ''

score = 0
for i, q in enumerate(session['q']):
    correct = get_correct_ans(q).strip().lower()
    resp = answers[i].strip().lower()
    if resp and resp == correct:
        score += 1

estPresent = score >= 2
report = {
    'sessionID': session.get('id'),
    'cours': session.get('c'),
    'mail': student_email,
    'score': f"{score}/{len(session.get('q',[]))}",
    'statut': 'PRÉSENT' if estPresent else 'ABSENT',
    'horaire': 'SIMULATED'
}
print('\nSimulated localStorage entry (rapport_final append):')
print(json.dumps(report, ensure_ascii=False, indent=2))
