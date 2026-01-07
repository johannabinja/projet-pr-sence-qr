#!/usr/bin/env python3
import json
try:
    from lzstring import LZString
    lz = LZString()
except Exception:
    lz = None

def encode_url(payload):
    j = json.dumps(payload, ensure_ascii=False)
    if lz:
        compressed = lz.compressToEncodedURIComponent(j)
        return 'http://localhost:8000/étudiants.html?data=' + compressed
    else:
        import base64
        b = base64.b64encode(j.encode('utf-8')).decode('ascii')
        urlsafe = b.replace('+', '-').replace('/', '_').rstrip('=')
        return 'http://localhost:8000/étudiants.html?data=' + urlsafe

data = {
    'id': 12345,
    'c': 'ExempleCours',
    's': '1',
    'k': '0000',
    't': '12:00',
    'q': [
        {'quest': 'Q1 ' + 'x'*800, 'ans': 'A1 ' + 'y'*200},
        {'quest': 'Q2 ' + 'x'*800, 'ans': 'A2 ' + 'y'*200},
        {'quest': 'Q3 ' + 'x'*800, 'ans': 'A3 ' + 'y'*200},
    ]
}

originals = [{'quest': q['quest'], 'ans': q['ans']} for q in data['q']]
MAX_URL_LEN = 1856
qLimit = 200
aLimit = 60
attempts = 0
truncated = False

url_before = encode_url(data)

print('initial_url_len:', len(url_before))

url = url_before
while len(url) > MAX_URL_LEN and attempts < 12:
    data['q'] = [
        {'quest': (o['quest'][:qLimit-1] + '…') if len(o['quest']) > qLimit else o['quest'],
         'ans': (o['ans'][:aLimit-1] + '…') if len(o['ans']) > aLimit else o['ans']}
        for o in originals
    ]
    url = encode_url(data)
    if len(url) <= MAX_URL_LEN:
        break
    qLimit = max(8, int(qLimit * 0.7))
    aLimit = max(3, int(aLimit * 0.6))
    attempts += 1
    truncated = True

while len(url) > MAX_URL_LEN and data['q']:
    data['q'].pop()
    url = encode_url(data)
    truncated = True

print('final_url_len:', len(url))
print('truncated:', truncated)
print('questions_remaining:', len(data['q']))
print('full_url:')
print(url)
