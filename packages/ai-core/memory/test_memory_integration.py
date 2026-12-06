"""
Test Memory Service PostgreSQL Integration
Creates a test account then tests all memory types
"""
import os
import sys
import uuid
import psycopg2

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

from memory.memory_service import UnifiedMemoryManager, MemoryType

def get_test_account():
    """Create or get a test account"""
    env_path = os.path.join(os.path.dirname(os.path.dirname(AI_CORE)), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                if line.startswith('DATABASE_URL='):
                    db_url = line.strip().split('=', 1)[1]
                    conn = psycopg2.connect(db_url)
                    cur = conn.cursor()

                    # Check if test account exists
                    test_email = "test-memory@example.com"
                    cur.execute("SELECT id FROM nexus.accounts WHERE email_normalized = %s", (test_email,))
                    row = cur.fetchone()

                    if row:
                        account_id = str(row[0])
                    else:
                        # Create test account
                        account_id = str(uuid.uuid4())
                        cur.execute("""
                            INSERT INTO nexus.accounts
                            (id, auth_issuer, auth_subject, email_normalized, status)
                            VALUES (%s, 'test', %s, %s, 'active')
                        """, (account_id, account_id, test_email))
                        conn.commit()

                    conn.close()
                    return account_id
    raise Exception("DATABASE_URL not found")

if __name__ == "__main__":
    print("=" * 60)
    print("Memory Service PostgreSQL Integration Test")
    print("=" * 60)

    try:
        # Get or create test account
        test_account_id = get_test_account()
        print(f"Test account ID: {test_account_id}")

        manager = UnifiedMemoryManager()

        # Test conversation memory
        conversation_id = "test-conversation-" + str(uuid.uuid4())
        context = {"user_preference": "dark_mode", "language": "english"}

        ctx_id = manager.conversation.store_conversation_context(test_account_id, conversation_id, context)
        print(f"Stored conversation context: {ctx_id}")

        retrieved = manager.conversation.retrieve_conversation_context(test_account_id, conversation_id)
        print(f"Retrieved context: {retrieved}")

        # Test working memory
        session_id = "test-session-" + str(uuid.uuid4())
        state = {"current_step": 1, "total_steps": 5}

        sess_id = manager.working.store_session_state(test_account_id, session_id, state, ttl_seconds=300)
        print(f"Stored session state: {sess_id}")

        sess_retrieved = manager.working.retrieve_session_state(test_account_id, session_id)
        print(f"Retrieved session state: {sess_retrieved}")

        # Test user memory
        pref_id = manager.user.store_user_preference(test_account_id, "theme", "dark")
        print(f"Stored user preference: {pref_id}")

        pref_retrieved = manager.user.retrieve_user_preference(test_account_id, "theme")
        print(f"Retrieved user preference: {pref_retrieved}")

        # Test episodic memory (conversation_id can be None or a valid UUID)
        event_id = manager.episodic.store_event(test_account_id, "message_sent", {"content": "hello"}, None)
        print(f"Stored event: {event_id}")

        events = manager.episodic.retrieve_recent_events(test_account_id, "message_sent", limit=5)
        print(f"Retrieved events: {len(events)} events")

        # Test semantic memory
        concept_id = manager.semantic.store_concept(test_account_id, "user_likes_dark_mode", "preference", {"value": True})
        print(f"Stored concept: {concept_id}")

        concept = manager.semantic.retrieve_concept(test_account_id, "user_likes_dark_mode")
        print(f"Retrieved concept: {concept}")

        print("\n" + "=" * 60)
        print("Memory Service PostgreSQL Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if manager and manager.db_connection and not manager.db_connection.closed:
            manager.db_connection.close()
            print("Database connection closed")
