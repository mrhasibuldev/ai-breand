"""
NexusAI Conversation Ownership Service
Provides ownership validation for conversations and messages

Creator: Hasibul Only
"""
import os
import sys
import uuid
import psycopg2
from typing import Optional

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

class ConversationOwnership:
    """Ownership validation for conversations and messages"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()

    def _get_db_connection(self):
        """Get database connection from environment"""
        env_path = os.path.join(REPO_ROOT, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('DATABASE_URL='):
                        db_url = line.strip().split('=', 1)[1]
                        return psycopg2.connect(db_url)
        raise Exception("DATABASE_URL not found in .env")

    def _ensure_connection(self):
        """Ensure database connection is alive"""
        if self.db_connection and self.db_connection.closed:
            self.db_connection = self._get_db_connection()

    def check_conversation_ownership(self, conversation_id: str, account_id: str) -> bool:
        """Check if a conversation belongs to the given account"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT account_id FROM nexus.conversations
                    WHERE id = %s AND deleted_at IS NULL
                """, (conversation_id,))
                row = cur.fetchone()
                if not row:
                    return False
                return row[0] == account_id
        except Exception as e:
            print(f"[ConversationOwnership] Ownership check error: {e}")
            return False

    def check_message_ownership(self, message_id: str, account_id: str) -> bool:
        """Check if a message belongs to the given account through conversation ownership"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    SELECT c.account_id FROM nexus.messages m
                    JOIN nexus.conversations c ON m.conversation_id = c.id
                    WHERE m.id = %s AND c.deleted_at IS NULL
                """, (message_id,))
                row = cur.fetchone()
                if not row:
                    return False
                return row[0] == account_id
        except Exception as e:
            print(f"[ConversationOwnership] Message ownership check error: {e}")
            return False

    def get_conversation_messages_authorized(self, conversation_id: str, account_id: str) -> bool:
        """Check if account is authorized to access messages from this conversation"""
        # Messages inherit ownership from their parent conversation
        return self.check_conversation_ownership(conversation_id, account_id)
