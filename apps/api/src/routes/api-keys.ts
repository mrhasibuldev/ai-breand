/**
 * API Key Management Routes
 * Manages API keys for public model access
 */

import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';
import {
  verifySessionToken,
} from '../auth-utils.js';
import crypto from 'crypto';

interface CreateKeyBody {
  name: string;
  scope?: string[];
}

export async function apiKeyRoutes(app: FastifyInstance) {
  const config = readDatabaseConfig();
  const db = createDatabaseClient(config);
  await db.connect();

  // Authentication middleware for each route
  const authenticate = async (request: FastifyRequest, reply: FastifyReply) => {
    const sessionToken = request.cookies.nexus_session;
    const sessionId = request.cookies.nexus_session_id;

    console.log('[API Keys] Auth check - sessionToken:', !!sessionToken, 'sessionId:', !!sessionId);

    if (!sessionToken) {
      console.log('[API Keys] No session token');
      return reply.status(401).send({ error: 'Authentication required' });
    }

    try {
      let matchedSession = null;

      if (sessionId) {
        const sessionResult = await db.query(
          `SELECT * FROM nexus.get_session_for_auth($1)`,
          [sessionId],
        );

        console.log('[API Keys] Session query result:', sessionResult.rows.length);

        if (sessionResult.rows.length > 0) {
          const sessionRow = sessionResult.rows[0] as {
            id: string;
            account_id: string;
            session_token_hash: string;
            expires_at: Date;
            revoked_at: Date | null;
            email_normalized: string;
            status: string;
          };
          const isValid = await verifySessionToken(sessionToken, sessionRow.session_token_hash);
          console.log('[API Keys] Session valid:', isValid);
          if (isValid) {
            matchedSession = sessionRow;
          }
        }
      }

      if (!matchedSession) {
        console.log('[API Keys] No matched session');
        return reply.status(401).send({ error: 'Authentication required' });
      }

      (request as any).accountId = matchedSession.account_id;
      console.log('[API Keys] Authenticated account:', matchedSession.account_id);
    } catch (error) {
      console.error('[API Keys] Auth error:', error);
      return reply.status(401).send({ error: 'Authentication required' });
    }
  };

  /**
   * POST /api/v1/keys
   * Create a new API key
   */
  app.post('/api/v1/keys', { onRequest: authenticate }, async (request: FastifyRequest, reply: FastifyReply) => {
    const accountId = (request as any).accountId;
    if (!accountId) {
      return reply.status(401).send({ error: 'Authentication required' });
    }

    const body = request.body as CreateKeyBody;
    const { name, scope } = body;

    if (!name) {
      return reply.status(400).send({ error: 'Name is required' });
    }

    try {
      // Generate API key (this would use Python service in production)
      const keyId = crypto.randomUUID();
      const keyPrefix = `nexus_${crypto.randomBytes(8).toString('hex')}`;
      const fullKey = `${keyPrefix}${crypto.randomBytes(32).toString('hex')}`;
      const keyHash = crypto.createHash('sha256').update(fullKey).digest('hex');

      // Store in database
      await db.query(
        `INSERT INTO nexus.api_keys (account_id, key_hash, key_prefix, name, scope)
         VALUES ($1, $2, $3, $4, $5)
         RETURNING id, key_prefix, created_at, expires_at`,
        [accountId, keyHash, keyPrefix, name, scope || ['read', 'write']]
      );

      const result = {
        key_id: keyId,
        key: fullKey, // Return full key only once
        key_prefix: keyPrefix,
        name,
        scope: scope || ['read', 'write'],
        created_at: new Date().toISOString()
      };

      return reply.status(201).send(result);
    } catch (error) {
      console.error('[API Keys] Creation error:', error);
      return reply.status(500).send({ error: 'Failed to create API key' });
    }
  });

  /**
   * GET /api/v1/keys
   * List all API keys for the authenticated user
   */
  app.get('/api/v1/keys', { onRequest: authenticate }, async (request: FastifyRequest, reply: FastifyReply) => {
    const accountId = (request as any).accountId;
    if (!accountId) {
      return reply.status(401).send({ error: 'Authentication required' });
    }

    try {
      const result = await db.query(
        `SELECT id, key_prefix, name, scope, status, created_at, last_used_at, expires_at
         FROM nexus.api_keys
         WHERE account_id = $1
         ORDER BY created_at DESC`,
        [accountId]
      );

      return reply.send({ keys: result.rows });
    } catch (error) {
      console.error('[API Keys] List error:', error);
      return reply.status(500).send({ error: 'Failed to list API keys' });
    }
  });

  /**
   * DELETE /api/v1/keys/:keyId
   * Revoke an API key
   */
  app.delete('/api/v1/keys/:keyId', { onRequest: authenticate }, async (request: FastifyRequest, reply: FastifyReply) => {
    const accountId = (request as any).accountId;
    if (!accountId) {
      return reply.status(401).send({ error: 'Authentication required' });
    }

    const { keyId } = request.params as { keyId: string };

    try {
      await db.query(
        `UPDATE nexus.api_keys
         SET status = 'revoked', revoked_at = clock_timestamp()
         WHERE id = $1 AND account_id = $2`,
        [keyId, accountId]
      );

      return reply.send({ message: 'API key revoked' });
    } catch (error) {
      console.error('[API Keys] Revoke error:', error);
      return reply.status(500).send({ error: 'Failed to revoke API key' });
    }
  });
}
