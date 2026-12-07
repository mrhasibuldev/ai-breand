# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

data = {
    'message': 'তুমি কেমন আছো?',
    'conversation_id': 'test_bengali_api',
    'user_id': 'guest'
}

print('Request data:', json.dumps(data, ensure_ascii=False))
r = requests.post(
    'http://localhost:4000/api/v1/ai/chat',
    json=data,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
print('Status:', r.status_code)
print('Response:', r.text[:500])
