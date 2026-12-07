# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Test: English message with Bengali history (using conversation_history)
data = {
    'message': 'What is your name?',
    'conversation_id': 'test_continuity2',
    'neural_only': True,
    'conversation_history': [
        {'role': 'user', 'content': 'তুমি কেমন আছো?'},
        {'role': 'assistant', 'content': 'আমি ভালো আছি।'}
    ]
}

print('=== Test: English with Bengali history (conversation_history) ===')
print('Request data:', json.dumps(data, ensure_ascii=False))
r = requests.post(
    'http://127.0.0.1:8000/orchestrate',
    json=data,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
print('Status:', r.status_code)
result = r.json()
print('Response:', result.get('response', '')[:200])
print('Language detected:', result.get('diagnostics', [{}])[0].get('language'))
print('Previous language:', result.get('diagnostics', [{}])[0].get('previous_language'))
print('Language continuity:', result.get('diagnostics', [{}])[0].get('language_continuity'))
