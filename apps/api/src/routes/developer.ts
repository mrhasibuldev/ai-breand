/**
 * Developer Routes
 *
 * API endpoints for the Developer Platform.
 * Provides model status, API key management, usage statistics, and platform information.
 *
 * NOTE: Model modification is not allowed. Only read operations and API key management.
 */

import { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import crypto from 'crypto';

// In-memory storage for API keys (in production, use database)
const apiKeys = new Map<string, {
  keyId: string;
  hashedKey: string;
  userId: string;
  name: string;
  permissions: string[];
  modelAccess: string[];
  createdAt: number;
  lastUsedAt?: number;
  requestCount: number;
}>();

// In-memory storage for usage statistics
const usageStats = new Map<string, {
  userId: string;
  requestCount: number;
  tokenCount: number;
  modelUsage: Record<string, number>;
  lastReset: number;
}>();

// In-memory storage for request history
const requestHistory: Array<{
  requestId: string;
  userId: string;
  apiKeyId: string;
  modelId: string;
  timestamp: number;
  latencyMs: number;
  success: boolean;
}> = [];

// Helper: Hash API key
function hashApiKey(key: string): string {
  return crypto.createHash('sha256').update(key).digest('hex');
}

// Helper: Generate API key
function generateApiKey(): string {
  return `nxai_${crypto.randomBytes(32).toString('hex')}`;
}

export async function developerRoutes(fastify: FastifyInstance) {
  /**
   * GET /api/v1/ai/models
   *
   * Returns model list from ML service (proxy endpoint).
   * This is a read-only endpoint.
   */
  fastify.get('/api/v1/ai/models', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000';
      const response = await fetch(`${AI_SERVICE_URL}/model/list`);
      
      if (response.ok) {
        const data = await response.json();
        return reply.send(data);
      } else {
        return reply.status(502).send({ error: 'ML service unavailable' });
      }
    } catch (error) {
      console.error('[API] Failed to fetch models from ML service:', error);
      return reply.status(502).send({ error: 'ML service unavailable' });
    }
  });

  /**
   * GET /api/v1/developer/models/status
   *
   * Returns model status from the Model Registry.
   * This is a read-only endpoint.
   */
  fastify.get('/api/v1/developer/models/status', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      // In a real implementation, this would query the ML service
      // For now, return static data based on Model Registry
      const models = [
        {
          id: 'nexus-core-01',
          name: 'Core-01',
          architecture: 'core01_decoder_only_transformer',
          version: '1.0.0',
          parameters: 8842560,
          checkpoint_status: 'candidate_primary',
          loading_status: 'unloaded',
          specialization: 'General Purpose',
          tokenizer: 'SentencePiece BPE 8K',
          context_config: 512,
          supported_languages: ['en', 'bn', 'banglish', 'mixed'],
          inference_availability: true,
        },
        {
          id: 'nexus-core-02',
          name: 'Core-02',
          architecture: 'core_decoder_only_transformer_sft',
          version: '1.0.0',
          parameters: 8842560,
          checkpoint_status: 'specialist_reasoning',
          loading_status: 'unloaded',
          specialization: 'Reasoning Specialist',
          tokenizer: 'SentencePiece BPE 8K',
          context_config: 512,
          supported_languages: ['en', 'bn', 'banglish', 'mixed'],
          inference_availability: true,
        },
        {
          id: 'nexus-core-03',
          name: 'Core-03',
          architecture: 'core_decoder_only_transformer_sft',
          version: '1.0.0',
          parameters: 8842560,
          checkpoint_status: 'specialist_math',
          loading_status: 'unloaded',
          specialization: 'Math Specialist',
          tokenizer: 'SentencePiece BPE 8K',
          context_config: 512,
          supported_languages: ['en', 'bn', 'banglish', 'mixed'],
          inference_availability: true,
        },
        {
          id: 'nexus-core-04',
          name: 'Core-04',
          architecture: 'core_decoder_only_transformer_sft',
          version: '1.0.0',
          parameters: 8842560,
          checkpoint_status: 'specialist_knowledge',
          loading_status: 'unloaded',
          specialization: 'Knowledge Specialist',
          tokenizer: 'SentencePiece BPE 8K',
          context_config: 512,
          supported_languages: ['en', 'bn', 'banglish', 'mixed'],
          inference_availability: true,
        },
        {
          id: 'nexus-medium',
          name: 'Medium',
          architecture: 'medium_transformer',
          version: '1.0.0',
          parameters: 2452544,
          checkpoint_status: 'fallback',
          loading_status: 'unloaded',
          specialization: 'Emergency Fallback',
          tokenizer: 'SentencePiece BPE 8K',
          context_config: 128,
          supported_languages: ['en', 'bn', 'banglish', 'mixed'],
          inference_availability: true,
        },
      ];

      // Check ML service health and real model status
      let inferenceStatus = 'unknown';
      let mlModelStatus: Record<string, unknown> | null = null;
      const mlBase = process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000';
      try {
        const healthResponse = await fetch(`${mlBase}/health`, {
          method: 'GET',
          signal: AbortSignal.timeout(5000),
        });
        inferenceStatus = healthResponse.ok ? 'online' : 'offline';
      } catch (error) {
        inferenceStatus = 'offline';
      }
      try {
        const statusResponse = await fetch(`${mlBase}/model/status`, {
          method: 'GET',
          signal: AbortSignal.timeout(8000),
        });
        if (statusResponse.ok) {
          mlModelStatus = (await statusResponse.json()) as Record<string, unknown>;
        }
      } catch {
        mlModelStatus = null;
      }

      // Reflect the real loaded model on the registry entry
      if (mlModelStatus?.model_loaded === true) {
        for (const m of models as Array<Record<string, unknown>>) {
          if (m.id === 'nexus-core-01') {
            m.loading_status = 'loaded';
            m.parameters = mlModelStatus.parameter_count ?? m.parameters;
            m.checkpoint_status = 'active';
          } else {
            m.loading_status = 'unloaded';
          }
        }
      }

      return reply.send({
        models,
        activeModel: mlModelStatus?.model_name ?? null,
        inferenceStatus,
        platformStatus: 'in_development',
      });
    } catch (error) {
      console.error('[Developer Routes] Error fetching model status:', error);
      return reply.status(500).send({
        error: 'Failed to fetch model status',
      });
    }
  });

  /**
   * POST /api/v1/developer/keys
   *
   * Create a new API key for a user.
   */
  fastify.post('/api/v1/developer/keys', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const body = request.body as {
        userId: string;
        name: string;
        permissions?: string[];
        modelAccess?: string[];
      };

      if (!body.userId || !body.name) {
        return reply.status(400).send({ error: 'userId and name are required' });
      }

      const keyId = crypto.randomUUID();
      const apiKey = generateApiKey();
      const hashedKey = hashApiKey(apiKey);

      apiKeys.set(keyId, {
        keyId,
        hashedKey,
        userId: body.userId,
        name: body.name,
        permissions: body.permissions || ['chat'],
        modelAccess: body.modelAccess || ['nexus-core-04'],
        createdAt: Date.now(),
        requestCount: 0,
      });

      // Return the plain API key (only shown once)
      return reply.send({
        keyId,
        apiKey,
        name: body.name,
        permissions: body.permissions || ['chat'],
        modelAccess: body.modelAccess || ['nexus-core-04'],
        createdAt: Date.now(),
      });
    } catch (error) {
      console.error('[Developer Routes] Error creating API key:', error);
      return reply.status(500).send({ error: 'Failed to create API key' });
    }
  });

  /**
   * GET /api/v1/developer/keys
   *
   * List API keys for a user.
   */
  fastify.get('/api/v1/developer/keys', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const { userId } = request.query as { userId?: string };

      if (!userId) {
        return reply.status(400).send({ error: 'userId is required' });
      }

      const userKeys = Array.from(apiKeys.values())
        .filter(key => key.userId === userId)
        .map(key => ({
          keyId: key.keyId,
          name: key.name,
          permissions: key.permissions,
          modelAccess: key.modelAccess,
          createdAt: key.createdAt,
          lastUsedAt: key.lastUsedAt,
          requestCount: key.requestCount,
        }));

      return reply.send({ keys: userKeys });
    } catch (error) {
      console.error('[Developer Routes] Error listing API keys:', error);
      return reply.status(500).send({ error: 'Failed to list API keys' });
    }
  });

  /**
   * DELETE /api/v1/developer/keys/:keyId
   *
   * Revoke an API key.
   */
  fastify.delete('/api/v1/developer/keys/:keyId', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const { keyId } = request.params as { keyId: string };

      if (!apiKeys.has(keyId)) {
        return reply.status(404).send({ error: 'API key not found' });
      }

      apiKeys.delete(keyId);

      return reply.send({ success: true, message: 'API key revoked' });
    } catch (error) {
      console.error('[Developer Routes] Error revoking API key:', error);
      return reply.status(500).send({ error: 'Failed to revoke API key' });
    }
  });

  /**
   * POST /api/v1/developer/keys/:keyId/rotate
   *
   * Rotate an API key (generate new key, keep same permissions).
   */
  fastify.post('/api/v1/developer/keys/:keyId/rotate', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const { keyId } = request.params as { keyId: string };

      const existingKey = apiKeys.get(keyId);
      if (!existingKey) {
        return reply.status(404).send({ error: 'API key not found' });
      }

      const newApiKey = generateApiKey();
      const newHashedKey = hashApiKey(newApiKey);

      existingKey.hashedKey = newHashedKey;
      existingKey.lastUsedAt = undefined;
      existingKey.requestCount = 0;

      // Return the new API key (only shown once)
      return reply.send({
        keyId,
        apiKey: newApiKey,
        name: existingKey.name,
        permissions: existingKey.permissions,
        modelAccess: existingKey.modelAccess,
        rotatedAt: Date.now(),
      });
    } catch (error) {
      console.error('[Developer Routes] Error rotating API key:', error);
      return reply.status(500).send({ error: 'Failed to rotate API key' });
    }
  });

  /**
   * GET /api/v1/developer/usage
   *
   * Get usage statistics for a user.
   */
  fastify.get('/api/v1/developer/usage', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const { userId } = request.query as { userId?: string };

      if (!userId) {
        return reply.status(400).send({ error: 'userId is required' });
      }

      const stats = usageStats.get(userId) || {
        userId,
        requestCount: 0,
        tokenCount: 0,
        modelUsage: {},
        lastReset: Date.now(),
      };

      return reply.send(stats);
    } catch (error) {
      console.error('[Developer Routes] Error fetching usage statistics:', error);
      return reply.status(500).send({ error: 'Failed to fetch usage statistics' });
    }
  });

  /**
   * GET /api/v1/developer/history
   *
   * Get request history for a user.
   */
  fastify.get('/api/v1/developer/history', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const { userId, limit } = request.query as { userId?: string; limit?: string };

      if (!userId) {
        return reply.status(400).send({ error: 'userId is required' });
      }

      const limitNum = limit ? parseInt(limit, 10) : 100;

      const history = requestHistory
        .filter(req => req.userId === userId)
        .slice(-limitNum)
        .reverse();

      return reply.send({ history });
    } catch (error) {
      console.error('[Developer Routes] Error fetching request history:', error);
      return reply.status(500).send({ error: 'Failed to fetch request history' });
    }
  });

  /**
   * GET /api/v1/developer/documentation
   *
   * Get API documentation.
   */
  fastify.get('/api/v1/developer/documentation', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const documentation = {
        version: '1.0.0',
        baseUrl: '/api/v1',
        endpoints: [
          {
            path: '/ai/chat',
            method: 'POST',
            description: 'Send a message to the AI and get a response',
            parameters: {
              message: 'string (required)',
              conversationId: 'string (optional)',
              context: 'array (optional)',
              modelId: 'string (optional)',
            },
            response: {
              response: 'string',
              conversationId: 'string',
              messageId: 'string',
            },
          },
          {
            path: '/ai/models',
            method: 'GET',
            description: 'List available models',
            response: {
              models: 'array',
            },
          },
          {
            path: '/developer/models/status',
            method: 'GET',
            description: 'Get model status and platform information',
            response: {
              models: 'array',
              activeModel: 'string',
              inferenceStatus: 'string',
              platformStatus: 'string',
            },
          },
        ],
        authentication: {
          type: 'API Key',
          header: 'X-API-Key',
        },
        rateLimits: {
          default: '100 requests per minute',
          authenticated: '1000 requests per minute',
        },
      };

      return reply.send(documentation);
    } catch (error) {
      console.error('[Developer Routes] Error fetching documentation:', error);
      return reply.status(500).send({ error: 'Failed to fetch documentation' });
    }
  });
}
