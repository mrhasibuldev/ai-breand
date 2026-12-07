# -*- coding: utf-8 -*-
import requests
import json
import sys

# Set UTF-8 encoding for stdout
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

def test_message(message, conversation_id, description):
    data = {
        'message': message,
        'conversation_id': conversation_id,
        'user_id': 'guest'
    }
    print(f'\n=== {description} ===')
    print('Request:', message)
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
    print('Language detected (from trace):', result.get('executionRecord', {}).get('language', 'N/A') if result.get('executionRecord') else 'N/A')
    return result

# Test 1: Bengali greeting
test_message('তুমি কেমন আছো?', 'test_multilingual_bn', 'Bengali Greeting')

# Test 2: English greeting
test_message('Hello, how are you?', 'test_multilingual_en', 'English Greeting')

# Test 3: Banglish greeting
test_message('Tumi kemon acho?', 'test_multilingual_bl', 'Banglish Greeting')

# Test 4: Bengali factual question
test_message('বাংলাদেশের রাজধানী কোথায়?', 'test_multilingual_bn2', 'Bengali Factual Question')

# Test 5: English factual question
test_message('What is the capital of Bangladesh?', 'test_multilingual_en2', 'English Factual Question')

print('\n=== All tests completed ===')
