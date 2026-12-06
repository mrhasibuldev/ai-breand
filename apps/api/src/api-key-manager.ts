/**
 * API Key Manager (TypeScript)
 * Handles API key verification for public API
 */

import crypto from 'crypto';
import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';

interface APIKeyInfo {
  key_id: string;
  account_id: string;
  key_prefix: string;
  name: string;
  scope: string[];
  status: string;
  rate_limit_per_minute: number;
  rate_limit_per_day: number;
}

class APIKeyManager {
  private db: any;

  constructor() {
    const config = readDatabaseConfig();
    this.db = createDatabaseClient(config);
  }

  /**
   * Verify an API key and return its metadata
   * Returns null if key is invalid or revoked
   */
  async verify_api_key(key: string): Promise<APIKeyInfo | null> {
    if (!key || !key.startsWith("nexus_")) {
      return null;
    }

    // Hash the key for lookup
    const keyHash = crypto.createHash('sha256').update(key).digest('hex');

    try {
      await this.db.connect();

      const result = await this.db.query(
        `SELECT id, account_id, key_prefix, name, scope, status,
                expires_at, revoked_at, rate_limit_per_minute, rate_limit_per_day
         FROM nexus.api_keys
         WHERE key_hash = $1 AND status = 'active'`,
        [keyHash]
      );

      if (result.rows.length === 0) {
        return null;
      }

      const row = result.rows[0];

      // Check expiration
      if (row.expires_at && new Date(row.expires_at) < new Date()) {
        return null;
      }

      // Check revocation
      if (row.revoked_at) {
        return null;
      }

      // Update last_used_at
      await this.db.query(
        `UPDATE nexus.api_keys
         SET last_used_at = clock_timestamp()
         WHERE id = $1`,
        [row.id]
      );

      return {
        key_id: row.id,
        account_id: row.account_id,
        key_prefix: row.key_prefix,
        name: row.name,
        scope: row.scope || ['read', 'write'],
        status: row.status,
        rate_limit_per_minute: row.rate_limit_per_minute || 60,
        rate_limit_per_day: row.rate_limit_per_day || 1000
      };
    } catch (error) {
      console.error('[APIKeyManager] Verification error:', error);
      return null;
    }
  }

  /**
   * Generate a new API key
   */
  async generate_api_key(account_id: string, name: string, scope?: string[], expires_days?: number) {
    const keyRaw = crypto.randomBytes(32).toString('hex');
    const keyPrefix = `nexus_${keyRaw.substring(0, 8)}`;
    const fullKey = `${keyPrefix}${keyRaw}`;
    const keyHash = crypto.createHash('sha256').update(fullKey).digest('hex');

    const expiresAt = expires_days
      ? new Date(Date.now() + expires_days * 24 * 60 * 60 * 1000)
      : null;

    try {
      await this.db.connect();

      const result = await this.db.query(
        `INSERT INTO nexus.api_keys (account_id, key_hash, key_prefix, name, scope, expires_at)
         VALUES ($1, $2, $3, $4, $5, $6)
         RETURNING id, key_prefix, created_at, expires_at`,
        [account_id, keyHash, keyPrefix, name, scope || ['read', 'write'], expiresAt]
      );

      return {
        key: fullKey,
        key_id: result.rows[0].id,
        key_prefix: result.rows[0].key_prefix,
        created_at: result.rows[0].created_at,
        expires_at: result.rows[0].expires_at
      };
    } catch (error) {
      console.error('[APIKeyManager] Generation error:', error);
      throw error;
    }
  }

  /**
   * Revoke an API key
   */
  async revoke_api_key(account_id: string, key_id: string): Promise<boolean> {
    try {
      await this.db.connect();

      await this.db.query(
        `UPDATE nexus.api_keys
         SET status = 'revoked', revoked_at = clock_timestamp()
         WHERE id = $1 AND account_id = $2`,
        [key_id, account_id]
      );

      return true;
    } catch (error) {
      console.error('[APIKeyManager] Revocation error:', error);
      return false;
    }
  }

  /**
   * List API keys for an account
   */
  async list_api_keys(account_id: string) {
    try {
      await this.db.connect();

      const result = await this.db.query(
        `SELECT id, key_prefix, name, scope, status, created_at,
                expires_at, last_used_at, revoked_at
         FROM nexus.api_keys
         WHERE account_id = $1
         ORDER BY created_at DESC`,
        [account_id]
      );

      return result.rows;
    } catch (error) {
      console.error('[APIKeyManager] List error:', error);
      return [];
    }
  }
}

export { APIKeyManager };
