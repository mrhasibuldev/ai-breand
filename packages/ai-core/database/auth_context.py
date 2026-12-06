"""
NexusAI Auth Context Database Utility
Sets transaction-scoped authenticated account_id for RLS policies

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

class AuthContext:
    """Sets transaction-scoped authenticated account_id for RLS"""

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

    def set_authenticated_account(self, account_id: str):
        """Set the authenticated account_id for the current transaction"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                # Use SET LOCAL for transaction-scoped setting (no commit)
                cur.execute("SET LOCAL nexus.authenticated_account_id = %s", (account_id,))
                # Don't commit - keep it in the same transaction
        except Exception as e:
            print(f"[AuthContext] Failed to set authenticated account: {e}")
            self.db_connection.rollback()
            raise

    def clear_authenticated_account(self):
        """Clear the authenticated account_id (end of transaction)"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("SET LOCAL nexus.authenticated_account_id = ''")
                # Don't commit - keep it in the same transaction
        except Exception as e:
            print(f"[AuthContext] Failed to clear authenticated account: {e}")
            self.db_connection.rollback()
            raise

    def with_auth_context(self, account_id: str):
        """Context manager to set and clear auth context automatically"""
        from contextlib import contextmanager

        @contextmanager
        def _auth_context():
            self.set_authenticated_account(account_id)
            try:
                yield
            finally:
                self.clear_authenticated_account()

        return _auth_context()
