"""API Key Management for Public Model Access"""
import os, sys, uuid, secrets, hashlib, psycopg2
from datetime import datetime, timezone, timedelta

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path: sys.path.insert(0, AI_CORE)
REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))

class APIKeyManager:
    def __init__(self, db_connection=None):
        self.db_connection = db_connection or self._get_db_connection()

    def _get_db_connection(self):
        env_path = os.path.join(REPO_ROOT, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('DATABASE_URL='):
                        return psycopg2.connect(line.strip().split('=', 1)[1])
        raise Exception("DATABASE_URL not found")

    def generate_api_key(self, account_id: str, name: str, scope=None, expires_days=365):
        key_raw = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(key_raw.encode()).hexdigest()
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_days) if expires_days else None
        
        conn = self._get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO nexus.api_keys (account_id, key_hash, key_prefix, name, scope, expires_at)
                    VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, key_prefix, created_at, expires_at
                """, (account_id, key_hash, f"nexus_{key_raw[:8]}", name, scope or ['read', 'write'], expires_at))
                result = cur.fetchone()
                conn.commit()
                return {'key': f"nexus_{key_raw}", 'key_id': result[0], 'key_prefix': result[1]}
        except: conn.rollback(); raise

    def verify_api_key(self, key: str):
        if not key.startswith("nexus_"): return None
        key_hash = hashlib.sha256(key[6:].encode()).hexdigest()
        conn = self._get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id, account_id, scope FROM nexus.api_keys WHERE key_hash=%s AND status='active'", (key_hash,))
                row = cur.fetchone()
                if not row: return None
                cur.execute("UPDATE nexus.api_keys SET last_used_at=clock_timestamp() WHERE id=%s", (row[0],))
                conn.commit()
                return {'key_id': row[0], 'account_id': row[1], 'scope': row[2]}
        except: return None

    def revoke_api_key(self, account_id: str, key_id: str):
        conn = self._get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("UPDATE nexus.api_keys SET status='revoked', revoked_at=clock_timestamp() WHERE id=%s AND account_id=%s", (key_id, account_id))
                conn.commit()
                return True
        except: return False

    def list_api_keys(self, account_id: str):
        conn = self._get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT id, key_prefix, name, scope, status, created_at FROM nexus.api_keys WHERE account_id=%s ORDER BY created_at DESC", (account_id,))
                return [{'key_id': r[0], 'key_prefix': r[1], 'name': r[2], 'scope': r[3], 'status': r[4], 'created_at': r[5]} for r in cur.fetchall()]
        except: return []
