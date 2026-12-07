# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

data = {
    'message': 'What is 2+2?',
    'conversation_id': 'test_math_validation',
    'neural_only': True
}

print('Request data:', json.dumps(data, ensure_ascii=False))
r = requests.post(
    'http://127.0.0.1:8000/orchestrate',
    json=data,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
print('Status:', r.status_code)
result = r.json()
print('Response:', result.get('response', '')[:200])
print('\nFull diagnostics:')
print(json.dumps(result.get('diagnostics', [{}])[0], indent=2, ensure_ascii=False))
