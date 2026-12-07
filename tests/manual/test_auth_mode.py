# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

def test_message(message, conversation_id, user_id, description):
    data = {
        'message': message,
        'conversation_id': conversation_id,
        'user_id': user_id
    }
    print(f'\n=== {description} ===')
    print('Request:', message)
    print('User ID:', user_id)
    r = requests.post(
        'http://localhost:4000/api/v1/ai/chat',
        json=data,
        headers={'Content-Type': 'application/json; charset=utf-8'}
    )
    print('Status:', r.status_code)
    result = r.json()
    print('Response:', result.get('response', '')[:200])
    print('Model used:', result.get('modelUsed'))
    print('Intent:', result.get('intent'))
    print('Neural ran:', result.get('neuralRan'))
    return result

# Test Guest Mode
test_message('Hello', 'test_guest_auth', 'guest', 'Guest Mode - English')

# Test Authenticated Mode (simulated with a user ID)
test_message('Hello', 'test_guest_auth', 'user123', 'Authenticated Mode - English')

# Test Bengali in Guest Mode
test_message('তুমি কেমন আছো?', 'test_guest_auth_bn', 'guest', 'Guest Mode - Bengali')

# Test Bengali in Authenticated Mode
test_message('তুমি কেমন আছো?', 'test_guest_auth_bn', 'user123', 'Authenticated Mode - Bengali')

print('\n=== Guest vs Authenticated tests completed ===')
