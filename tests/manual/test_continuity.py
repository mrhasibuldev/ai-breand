# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

# Test 1: Bengali message
data1 = {
    'message': 'তুমি কেমন আছো?',
    'conversation_id': 'test_continuity',
    'neural_only': True,
    'history': [
        {'role': 'user', 'content': 'তুমি কেমন আছো?'}
    ]
}

print('=== Test 1: Bengali ===')
print('Request data:', json.dumps(data1, ensure_ascii=False))
r1 = requests.post(
    'http://127.0.0.1:8000/orchestrate',
    json=data1,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
print('Status:', r1.status_code)
result1 = r1.json()
print('Response:', result1.get('response', '')[:200])
print('Language detected:', result1.get('diagnostics', [{}])[0].get('language'))

# Test 2: English message with Bengali history
data2 = {
    'message': 'What is your name?',
    'conversation_id': 'test_continuity',
    'neural_only': True,
    'history': [
        {'role': 'user', 'content': 'তুমি কেমন আছো?'},
        {'role': 'assistant', 'content': 'আমি ভালো আছি।'}
    ]
}

print('\n=== Test 2: English with Bengali history ===')
print('Request data:', json.dumps(data2, ensure_ascii=False))
r2 = requests.post(
    'http://127.0.0.1:8000/orchestrate',
    json=data2,
    headers={'Content-Type': 'application/json; charset=utf-8'}
)
print('Status:', r2.status_code)
result2 = r2.json()
print('Response:', result2.get('response', '')[:200])
print('Language detected:', result2.get('diagnostics', [{}])[0].get('language'))
print('Previous language:', result2.get('diagnostics', [{}])[0].get('previous_language'))
print('Language continuity:', result2.get('diagnostics', [{}])[0].get('language_continuity'))
