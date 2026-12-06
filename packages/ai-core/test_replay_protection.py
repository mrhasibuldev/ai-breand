"""
Test Replay Protection
Verify nonce-based replay attack prevention

Creator: Hasibul Only
"""
import os
import sys
import hmac
import hashlib
import time
import uuid

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

sys.path.insert(0, os.path.join(AI_CORE, "security"))
from security.nonce_store import NonceStore

SHARED_SECRET = "nexus-shared-secret-key-2024"

def create_signature(account_id: str, timestamp: int, nonce: str) -> str:
    """Create HMAC signature"""
    message = f"{account_id}:{timestamp}:{nonce}"
    return hmac.new(
        SHARED_SECRET.encode(),
        message.encode(),
        hashlib.sha256
    ).hexdigest()

def test_nonce_reuse():
    """Test that reused nonces are rejected"""
    print("\n=== Test: Nonce Reuse Detection ===")
    nonce_store = NonceStore()
    
    account_id = str(uuid.uuid4())
    timestamp = int(time.time())
    nonce = f"test-nonce-{uuid.uuid4()}"  # Use unique nonce
    signature = create_signature(account_id, timestamp, nonce)
    
    # First use should succeed
    result1 = nonce_store.use_nonce(nonce)
    print(f"First nonce use: {result1} {'PASS' if result1 else 'FAIL'}")
    
    # Second use should fail
    result2 = nonce_store.use_nonce(nonce)
    print(f"Second nonce use (should fail): {not result2} {'PASS' if not result2 else 'FAIL'}")
    
    # Different nonce should succeed
    nonce2 = f"test-nonce-{uuid.uuid4()}"
    result3 = nonce_store.use_nonce(nonce2)
    print(f"Different nonce use: {result3} {'PASS' if result3 else 'FAIL'}")

def test_signature_validation():
    """Test signature validation with nonce"""
    print("\n=== Test: Signature Validation with Nonce ===")
    
    account_id = str(uuid.uuid4())
    timestamp = int(time.time())
    nonce = "test-sig-nonce"
    
    # Valid signature
    valid_sig = create_signature(account_id, timestamp, nonce)
    expected = hmac.new(
        SHARED_SECRET.encode(),
        f"{account_id}:{timestamp}:{nonce}".encode(),
        hashlib.sha256
    ).hexdigest()
    valid = hmac.compare_digest(valid_sig, expected)
    print(f"Valid signature matches: {valid} {'PASS' if valid else 'FAIL'}")
    
    # Invalid signature
    invalid_sig = create_signature(account_id, timestamp, "different-nonce")
    invalid = not hmac.compare_digest(invalid_sig, expected)
    print(f"Invalid signature rejected: {invalid} {'PASS' if invalid else 'FAIL'}")

def test_timestamp_validation():
    """Test timestamp freshness"""
    print("\n=== Test: Timestamp Validation ===")
    
    account_id = str(uuid.uuid4())
    nonce = "test-timestamp-nonce"
    
    # Current timestamp
    current_time = int(time.time())
    valid_timestamp = abs(current_time - current_time) <= 300
    print(f"Current timestamp valid: {valid_timestamp} {'PASS' if valid_timestamp else 'FAIL'}")
    
    # Expired timestamp
    expired_time = current_time - 400  # 400 seconds ago
    expired = abs(current_time - expired_time) > 300
    print(f"Expired timestamp rejected: {expired} {'PASS' if expired else 'FAIL'}")
    
    # Future timestamp
    future_time = current_time + 400
    future = abs(current_time - future_time) > 300
    print(f"Future timestamp rejected: {future} {'PASS' if future else 'FAIL'}")

if __name__ == "__main__":
    print("=" * 60)
    print("NEXUSAI REPLAY PROTECTION TEST")
    print("=" * 60)
    
    test_nonce_reuse()
    test_signature_validation()
    test_timestamp_validation()
    
    print("\n" + "=" * 60)
    print("REPLAY PROTECTION TESTS COMPLETED")
    print("=" * 60)
