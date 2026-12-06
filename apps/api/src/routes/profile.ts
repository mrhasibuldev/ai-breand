/**
 * API Routes - Profile
 *
 * Profile management endpoints using database repository
 * Requires authentication via HTTP-only session cookie
 */

import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';
import { ProfileRepository } from '@nexusai/repositories';
import { authMiddleware } from '../middleware/auth.js';
import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';

export async function profileRoutes(app: FastifyInstance) {
  const config = readDatabaseConfig();
  const db = createDatabaseClient(config);
  await db.connect();

  const profileRepo = new ProfileRepository(db);

  // GET /api/v1/profile - Get current user's profile
  app.get(
    '/api/v1/profile',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      try {
        await db.setAuthenticatedAccount(accountId);
        const profile = await profileRepo.findByAccountId(accountId);
        await db.clearAuthenticatedAccount();

        if (!profile) {
          return reply.status(404).send({ error: 'Profile not found' });
        }

        return reply.send(profile);
      } catch (error) {
        console.error('[Profile] Error fetching profile:', error);
        try {
          await db.clearAuthenticatedAccount();
        } catch {}
        throw error;
      }
    },
  );

  // POST /api/v1/profile - Create profile
  app.post(
    '/api/v1/profile',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const body = request.body as any;

      try {
        await db.setAuthenticatedAccount(accountId);
        const profile = await profileRepo.create({
          accountId,
          displayName: body.displayName,
          ageBand: body.ageBand,
          locale: body.locale,
          timezone: body.timezone,
        });
        await db.clearAuthenticatedAccount();

        return reply.status(201).send(profile);
      } catch (error) {
        console.error('[Profile] Error creating profile:', error);
        try {
          await db.clearAuthenticatedAccount();
        } catch {}
        throw error;
      }
    },
  );

  // PUT /api/v1/profile - Update profile
  app.put(
    '/api/v1/profile',
    { preHandler: authMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId;

      if (!accountId) {
        return reply.status(401).send({ error: 'Unauthorized' });
      }

      const body = request.body as any;

      try {
        await db.setAuthenticatedAccount(accountId);
        const profile = await profileRepo.update(accountId, {
          displayName: body.displayName,
          ageBand: body.ageBand,
          locale: body.locale,
          timezone: body.timezone,
        });
        await db.clearAuthenticatedAccount();

        if (!profile) {
          return reply.status(404).send({ error: 'Profile not found' });
        }

        return reply.send(profile);
      } catch (error) {
        console.error('[Profile] Error updating profile:', error);
        try {
          await db.clearAuthenticatedAccount();
        } catch {}
        throw error;
      }
    },
  );
}
