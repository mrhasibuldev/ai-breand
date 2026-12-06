/**
 * API Routes - Conversations
 *
 * Conversation management endpoints using database repository
 * Requires authentication via HTTP-only session cookie
 */

import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';
import { ConversationRepository, MessageRepository } from '@nexusai/repositories';
import { authMiddleware } from '../middleware/auth.js';
import { randomBytes, createHash } from 'crypto';
import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';

export async function conversationRoutes(app: FastifyInstance) {
  const config = readDatabaseConfig();
  const db = createDatabaseClient(config);
  await db.connect();

  const conversationRepo = new ConversationRepository(db);
  const messageRepo = new MessageRepository(db);

  // GET /api/v1/conversations - List user's conversations
  app.get(
    '/api/v1/conversations',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      await db.setAuthenticatedAccount(accountId);
      try {
        const conversations = await conversationRepo.listWithStats(accountId);
        // Preserve the existing snake_case contract + additive stats fields.
        return reply.send(
          conversations.map((c) => ({
            id: c.id,
            account_id: c.accountId,
            status: c.status,
            title: c.title ?? null,
            started_at: c.startedAt,
            ended_at: c.endedAt ?? null,
            deleted_at: c.deletedAt ?? null,
            is_pinned: c.isPinned ?? false,
            message_count: c.messageCount,
            last_message_preview: c.lastMessagePreview ?? null,
            last_activity_at: c.lastActivityAt,
          })),
        );
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // GET /api/v1/conversations/:id - Get specific conversation with messages
  app.get(
    '/api/v1/conversations/:id',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      await db.setAuthenticatedAccount(accountId);
      try {
        const conversation = await conversationRepo.findById(accountId, id);

        if (!conversation) {
          return reply.status(404).send({ error: 'Conversation not found' });
        }

        const messages = await messageRepo.listByConversationId(id);

        // Map conversation to snake_case for API response consistency
        return reply.send({
          conversation: {
            id: conversation.id,
            account_id: conversation.accountId,
            status: conversation.status,
            title: conversation.title ?? null,
            started_at: conversation.startedAt,
            ended_at: conversation.endedAt ?? null,
            deleted_at: conversation.deletedAt ?? null,
            is_pinned: conversation.isPinned ?? false,
          },
          messages,
        });
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // POST /api/v1/conversations - Create new conversation
  app.post(
    '/api/v1/conversations',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const body = request.body as any;

      await db.setAuthenticatedAccount(accountId);
      try {
        const conversation = await conversationRepo.create({
          accountId,
          title: body.title,
        });

        // Map to snake_case for API response consistency
        return reply.status(201).send({
          id: conversation.id,
          account_id: conversation.accountId,
          status: conversation.status,
          title: conversation.title ?? null,
          started_at: conversation.startedAt,
          ended_at: conversation.endedAt ?? null,
          deleted_at: conversation.deletedAt ?? null,
          is_pinned: conversation.isPinned ?? false,
        });
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // PATCH /api/v1/conversations/:id - Update conversation title
  app.patch(
    '/api/v1/conversations/:id',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };
      const body = request.body as { title: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      if (!body.title || body.title.trim().length === 0) {
        return reply.status(400).send({ error: 'Title is required' });
      }

      await db.setAuthenticatedAccount(accountId);
      try {
        const conversation = await conversationRepo.updateTitle(accountId, id, body.title.trim());

        if (!conversation) {
          return reply.status(404).send({ error: 'Conversation not found' });
        }

        return reply.send({
          id: conversation.id,
          account_id: conversation.accountId,
          status: conversation.status,
          title: conversation.title ?? null,
          started_at: conversation.startedAt,
          ended_at: conversation.endedAt ?? null,
          deleted_at: conversation.deletedAt ?? null,
          is_pinned: conversation.isPinned ?? false,
        });
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // POST /api/v1/conversations/:id/messages - Add message to conversation
  app.post(
    '/api/v1/conversations/:id/messages',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      await db.setAuthenticatedAccount(accountId);
      try {
        // Verify conversation ownership
        const conversation = await conversationRepo.findById(accountId, id);
        if (!conversation) {
          return reply.status(404).send({ error: 'Conversation not found' });
        }

        const body = request.body as any;
        const message = await messageRepo.create({
          conversationId: id,
          senderRole: body.senderRole,
          content: body.content,
        });

        return reply.status(201).send(message);
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // DELETE /api/v1/conversations/:id - Delete conversation
  app.delete(
    '/api/v1/conversations/:id',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      await db.setAuthenticatedAccount(accountId);
      try {
        const deleted = await conversationRepo.delete(accountId, id);

        if (!deleted) {
          return reply.status(404).send({ error: 'Conversation not found' });
        }

        return reply.status(204).send();
      } finally {
        await db.clearAuthenticatedAccount();
      }
    },
  );

  // PATCH /api/v1/conversations/:id/pin - Set pin status
  app.patch(
    '/api/v1/conversations/:id/pin',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };
      const body = request.body as { is_pinned: boolean };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const conversation = await conversationRepo.setPinStatus(accountId, id, body.is_pinned);

      if (!conversation) {
        return reply.status(404).send({ error: 'Conversation not found' });
      }

      return reply.send({
        id: conversation.id,
        account_id: conversation.accountId,
        status: conversation.status,
        title: conversation.title ?? null,
        started_at: conversation.startedAt,
        ended_at: conversation.endedAt ?? null,
        deleted_at: conversation.deletedAt ?? null,
        is_pinned: conversation.isPinned ?? false,
      });
    },
  );

  // GET /api/v1/conversations/pinned - List pinned conversations
  app.get(
    '/api/v1/conversations/pinned',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const pinned = await conversationRepo.listPinned(accountId);

      return reply.send(
        pinned.map((c) => ({
          id: c.id,
          account_id: c.accountId,
          status: c.status,
          title: c.title ?? null,
          started_at: c.startedAt,
          ended_at: c.endedAt ?? null,
          deleted_at: c.deletedAt ?? null,
          is_pinned: c.isPinned ?? false,
          message_count: c.messageCount,
          last_message_preview: c.lastMessagePreview ?? null,
          last_activity_at: c.lastActivityAt,
        })),
      );
    },
  );

  // POST /api/v1/conversations/:id/share-tokens - Create share token
  app.post(
    '/api/v1/conversations/:id/share-tokens',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };
      const body = request.body as { expires_in_hours?: number; max_access?: number };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      // Verify ownership
      const conversation = await conversationRepo.findById(accountId, id);
      if (!conversation) {
        return reply.status(404).send({ error: 'Conversation not found' });
      }

      // Generate secure random token (32 bytes = 256 bits)
      const tokenBytes = randomBytes(32);
      const token = tokenBytes.toString('hex');
      const tokenHash = createHash('sha256').update(token).digest('hex');

      // Calculate expiration if provided
      const expiresAt = body.expires_in_hours
        ? new Date(Date.now() + body.expires_in_hours * 60 * 60 * 1000).toISOString()
        : undefined;

      const createTokenInput: any = {
        conversationId: id,
        accountId,
        tokenHash,
      };
      if (expiresAt !== undefined) {
        createTokenInput.expiresAt = expiresAt;
      }
      if (body.max_access !== undefined) {
        createTokenInput.maxAccess = body.max_access;
      }

      const shareToken = await conversationRepo.createShareToken(createTokenInput);

      // Return share URL (token is in URL, hash is validated server-side)
      const shareUrl = `${process.env.WEB_ORIGIN || 'http://localhost:3000'}/share/${token}`;

      return reply.status(201).send({
        id: shareToken.id,
        share_url: shareUrl,
        expires_at: shareToken.expiresAt || null,
        max_access: shareToken.maxAccess || null,
      });
    },
  );

  // GET /api/v1/conversations/:id/share-tokens - List share tokens for a conversation
  app.get(
    '/api/v1/conversations/:id/share-tokens',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const tokens = await conversationRepo.listShareTokens(id, accountId);

      return reply.send(
        tokens.map((t) => ({
          id: t.id,
          created_at: t.createdAt,
          expires_at: t.expiresAt || null,
          access_count: t.accessCount,
          max_access: t.maxAccess || null,
          revoked_at: t.revokedAt || null,
        })),
      );
    },
  );

  // DELETE /api/v1/conversations/:id/share-tokens/:tokenId - Revoke share token
  app.delete(
    '/api/v1/conversations/:id/share-tokens/:tokenId',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;
      const { id } = request.params as { id: string };
      const { tokenId } = request.params as { tokenId: string };

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const revoked = await conversationRepo.revokeShareToken(accountId, tokenId);

      if (!revoked) {
        return reply.status(404).send({ error: 'Share token not found' });
      }

      return reply.status(204).send();
    },
  );
}
