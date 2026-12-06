"""
Test cross-user authorization in Stage C7 API

Creator: Hasibul Only
"""
import requests
import uuid

# Test the updated API with account_id validation
API_URL = "http://localhost:8003"
INTERNAL_KEY = "nexus-internal-key"
VALID_ACCOUNT_ID = "eede6ad1-43eb-4d4f-8736-f07629aa29b5"

def test_task_creation_with_header():
    """Test task creation with account_id header"""
    print("=" * 60)
    print("TEST: Task Creation with Account ID Header")
    print("=" * 60)

    headers = {
        "X-Internal-API-Key": INTERNAL_KEY,
        "X-Account-Id": VALID_ACCOUNT_ID
    }

    # Test 1: Valid account_id in header
    print("\n--- Test 1: Valid account_id in header ---")
    response = requests.post(
        f"{API_URL}/tasks",
        json={
            "task_description": "What is AI?",
            "capability_required": "conversation"
        },
        headers=headers
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 200, "Expected 200 OK"
    print("PASS: Valid account_id header accepted")

    # Test 2: Missing account_id header
    print("\n--- Test 2: Missing account_id header ---")
    headers_no_account = {
        "X-Internal-API-Key": INTERNAL_KEY
    }
    response = requests.post(
        f"{API_URL}/tasks",
        json={
            "task_description": "What is AI?",
            "capability_required": "conversation"
        },
        headers=headers_no_account
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 401, "Expected 401 Unauthorized"
    print("PASS: Missing account_id header rejected")

    # Test 3: Invalid account_id format
    print("\n--- Test 3: Invalid account_id format ---")
    headers_invalid = {
        "X-Internal-API-Key": INTERNAL_KEY,
        "X-Account-Id": "invalid-uuid"
    }
    response = requests.post(
        f"{API_URL}/tasks",
        json={
            "task_description": "What is AI?",
            "capability_required": "conversation"
        },
        headers=headers_invalid
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 400, "Expected 400 Bad Request"
    print("PASS: Invalid account_id format rejected")

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == "__main__":
    try:
        test_task_creation_with_header()
    except requests.exceptions.ConnectionError:
        print("ERROR: Could not connect to API. Make sure the API is running on port 8003")
    except AssertionError as e:
        print(f"TEST FAILED: {e}")
