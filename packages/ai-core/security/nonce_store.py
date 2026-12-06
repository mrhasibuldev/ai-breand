"""
NexusAI Nonce Store
Prevents replay attacks by tracking used nonces

Creator: Hasibul Only
"""
import os
import sys
import uuid
import psycopg2
from datetime import datetime, timezone, timedelta

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

class NonceStore:
    """Track used nonces to prevent replay attacks"""

    def __init__(self, db_connection=None):
        self.db_connection = db_connection
        if db_connection is None:
            self.db_connection = self._get_db_connection()
        self._ensure_table()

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

    def _ensure_table(self):
        """Create nonce tracking table if it doesn't exist"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS nexus.request_nonces (
                        nonce text PRIMARY KEY,
                        used_at timestamptz NOT NULL DEFAULT clock_timestamp(),
                        expires_at timestamptz NOT NULL
                    )
                """)
                # Create index for cleanup
                cur.execute("""
                    CREATE INDEX IF NOT EXISTS request_nonces_expires_idx
                    ON nexus.request_nonces (expires_at)
                """)
                self.db_connection.commit()
        except Exception as e:
            self.db_connection.rollback()
            print(f"[NonceStore] Error creating table: {e}")

    def use_nonce(self, nonce: str, ttl_seconds: int = 300) -> bool:
        """
        Mark a nonce as used. Returns True if successful, False if already used.
        TTL determines how long to keep the nonce record.
        """
        self._ensure_connection()
        try:
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl_seconds)
            with self.db_connection.cursor() as cur:
                # Try to insert - if it succeeds, nonce was unused
                cur.execute("""
                    INSERT INTO nexus.request_nonces (nonce, expires_at)
                    VALUES (%s, %s)
                """, (nonce, expires_at))
                self.db_connection.commit()
                return True
        except psycopg2.errors.UniqueViolation:
            # Nonce already used
            self.db_connection.rollback()
            return False
        except Exception as e:
            self.db_connection.rollback()
            print(f"[NonceStore] Error using nonce: {e}")
            return False

    def cleanup_expired(self):
        """Remove expired nonce records"""
        self._ensure_connection()
        try:
            with self.db_connection.cursor() as cur:
                cur.execute("""
                    DELETE FROM nexus.request_nonces
                    WHERE expires_at < clock_timestamp()
                """)
                self.db_connection.commit()
        except Exception as e:
            self.db_connection.rollback()
            print(f"[NonceStore] Error cleaning up: {e}")
