/**
 * Public Model API Routes
 * Provides public API for NexusAI model inference
 * Connected to real NexusAI Central Brain and native models
 */

import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import { readDatabaseConfig, createDatabaseClient } from '@nexusai/database-core';
import { APIKeyManager } from '../api-key-manager.js';
import { rateLimitApiKey, rateLimitUser } from '../rate-limit-public.js';
import { extractHMACHeaders, verifySignature } from '../hmac-auth.js';
import crypto from 'crypto';

interface ChatCompletionRequest {
  model: string;
  messages: Array<{ role: string; content: string }>;
  max_tokens?: number;
  temperature?: number;
}

interface ChatCompletionResponse {
  id: string;
  model: string;
  choices: Array<{
    index: number;
    message: { role: string; content: string };
    finish_reason: string;
  }>;
  usage: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

// Shared secret for HMAC signature (must match Python API)
const SHARED_SECRET = process.env.SHARED_SECRET || 'nexus-shared-secret-key-2024';

function createSignedHeaders(accountId: string) {
  const timestamp = Math.floor(Date.now() / 1000);
  const nonce = crypto.randomBytes(16).toString('hex');
  const message = `${accountId}:${timestamp}:${nonce}`;
  const signature = crypto
    .createHmac('sha256', SHARED_SECRET)
    .update(message)
    .digest('hex');

  return {
    'X-Account-Id': accountId,
    'X-Timestamp': timestamp.toString(),
    'X-Nonce': nonce,
    'X-Signature': signature
  };
}

export async function publicApiRoutes(app: FastifyInstance) {
  const config = readDatabaseConfig();
  const db = createDatabaseClient(config);
  await db.connect();
  const apiKeyManager = new APIKeyManager();

  const pythonApiUrl = process.env.PYTHON_API_URL || 'http://localhost:8003';
  const internalApiKey = process.env.INTERNAL_API_KEY || 'nexus-internal-key';

  /**
   * Authentication middleware supporting API key + optional HMAC
   */
  const authenticateRequest = async (request: FastifyRequest, reply: FastifyReply) => {
    const authHeader = request.headers.authorization;
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return reply.status(401).send({ error: 'Missing or invalid authorization header' });
    }

    const apiKey = authHeader.replace('Bearer ', '');
    const keyInfo = await apiKeyManager.verify_api_key(apiKey);

    if (!keyInfo) {
      return reply.status(401).send({ error: 'Invalid API key' });
    }

    // Optional HMAC verification if headers are present
    const hmacHeaders = extractHMACHeaders(request.headers);
    if (hmacHeaders) {
      const verification = await verifySignature(
        keyInfo.account_id,
        hmacHeaders.timestamp,
        hmacHeaders.nonce,
        hmacHeaders.signature
      );

      if (!verification.valid) {
        return reply.status(401).send({ error: verification.error || 'HMAC verification failed' });
      }
    }

    return keyInfo;
  };

  /**
   * POST /api/v1/chat/completions
   * Public API for model inference
   * Routes to actual NexusAI Central Brain and native models
   */
  app.post('/api/v1/chat/completions', async (request: FastifyRequest, reply: FastifyReply) => {
    const keyInfo = await authenticateRequest(request, reply);
    if (reply.raw.statusCode === 401) return; // Authentication failed

    const body = request.body as ChatCompletionRequest;
    const { model, messages, max_tokens, temperature } = body;

    if (!model || !messages) {
      return reply.status(400).send({ error: 'model and messages are required' });
    }

    // Extract user message from messages array
    const userMessage = messages.find(m => m.role === 'user')?.content || messages[0]?.content;
    if (!userMessage) {
      return reply.status(400).send({ error: 'No user message found' });
    }

    // Check rate limits
    const apiKeyLimit = rateLimitApiKey(keyInfo.key_id);
    if (!apiKeyLimit.allowed) {
      reply.header('X-RateLimit-Limit', '60');
      reply.header('X-RateLimit-Remaining', '0');
      reply.header('X-RateLimit-Reset', new Date(apiKeyLimit.resetTime).toISOString());
      return reply.status(429).send({ error: 'Rate limit exceeded', resetTime: apiKeyLimit.resetTime });
    }

    const userLimit = rateLimitUser(keyInfo.account_id);
    if (!userLimit.allowed) {
      reply.header('X-RateLimit-Limit', '1000');
      reply.header('X-RateLimit-Remaining', '0');
      reply.header('X-RateLimit-Reset', new Date(userLimit.resetTime).toISOString());
      return reply.status(429).send({ error: 'Daily quota exceeded', resetTime: userLimit.resetTime });
    }

    // Set rate limit headers
    reply.header('X-RateLimit-Limit', '60');
    reply.header('X-RateLimit-Remaining', apiKeyLimit.remaining.toString());
    reply.header('X-RateLimit-Reset', new Date(apiKeyLimit.resetTime).toISOString());

    const startTime = Date.now();

    try {
      // Route to actual NexusAI Python Stage C7 API
      const signedHeaders = createSignedHeaders(keyInfo.account_id);

      const pythonResponse = await fetch(`${pythonApiUrl}/tasks`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Internal-API-Key': internalApiKey,
          ...signedHeaders
        },
        body: JSON.stringify({
          task_description: userMessage,
          capability_required: 'conversation',
          model_id: model  // Pass selected model
        })
      });

      if (!pythonResponse.ok) {
        const errorText = await pythonResponse.text();
        console.error('[Public API] Python API error:', pythonResponse.status, errorText);
        return reply.status(500).send({ error: 'Model inference failed', details: errorText });
      }

      const pythonData = await pythonResponse.json();
      const responseText = pythonData.response || 'No response generated';
      const success = pythonData.success !== false;

      const latencyMs = Date.now() - startTime;

      // Calculate approximate token counts (character-based estimate)
      const promptTokens = Math.ceil(userMessage.length / 4);
      const completionTokens = Math.ceil(responseText.length / 4);

      const response: ChatCompletionResponse = {
        id: crypto.randomUUID(),
        model,
        choices: [{
          index: 0,
          message: {
            role: 'assistant',
            content: responseText
          },
          finish_reason: success ? 'stop' : 'error'
        }],
        usage: {
          prompt_tokens: promptTokens,
          completion_tokens: completionTokens,
          total_tokens: promptTokens + completionTokens
        }
      };

      // Log usage
      await db.query(
        `INSERT INTO nexus.api_usage (api_key_id, account_id, model_id, endpoint, request_tokens, response_tokens, total_tokens, status, latency_ms)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)`,
        [keyInfo.key_id, keyInfo.account_id, model, '/api/v1/chat/completions', promptTokens, completionTokens, promptTokens + completionTokens, success ? 'success' : 'error', latencyMs]
      );

      return reply.send(response);
    } catch (error) {
      console.error('[Public API] Inference error:', error);
      return reply.status(500).send({ error: 'Inference failed', details: error instanceof Error ? error.message : 'Unknown error' });
    }
  });

  /**
   * GET /api/v1/models
   * List available models from actual model registry
   */
  app.get('/api/v1/models', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      // Query Python API for registered models
      const pythonResponse = await fetch(`${pythonApiUrl}/models`, {
        method: 'GET',
        headers: {
          'X-Internal-API-Key': internalApiKey
        }
      });

      if (!pythonResponse.ok) {
        console.error('[Public API] Models API error:', pythonResponse.status);
        // Return known models as fallback
        const models = [
          { id: 'nexus-core-01', name: 'NexusAI Core-01', description: 'Base language model (8.8M params)', capabilities: ['conversation', 'english', 'bengali'] },
          { id: 'nexus-core-02', name: 'NexusAI Core-02', description: 'Reasoning specialist (20.3M params)', capabilities: ['reasoning', 'conversation'] },
          { id: 'nexus-core-03', name: 'NexusAI Core-03', description: 'Mathematics specialist (8.8M params)', capabilities: ['mathematics', 'conversation'] },
          { id: 'nexus-core-04', name: 'NexusAI Core-04', description: 'Knowledge specialist (33.4M params)', capabilities: ['knowledge', 'conversation'] },
          { id: 'nexus-medium', name: 'NexusAI Medium', description: 'Medium model (2.4M params)', capabilities: ['conversation'] }
        ];
        return reply.send({ data: models, note: 'Static fallback - Python API unavailable' });
      }

      const pythonData = await pythonResponse.json();
      return reply.send({ data: pythonData.models || pythonData });
    } catch (error) {
      console.error('[Public API] Models error:', error);
      // Return known models as fallback
      const models = [
        { id: 'nexus-core-01', name: 'NexusAI Core-01', description: 'Base language model (8.8M params)', capabilities: ['conversation', 'english', 'bengali'] },
        { id: 'nexus-core-02', name: 'NexusAI Core-02', description: 'Reasoning specialist (20.3M params)', capabilities: ['reasoning', 'conversation'] },
        { id: 'nexus-core-03', name: 'NexusAI Core-03', description: 'Mathematics specialist (8.8M params)', capabilities: ['mathematics', 'conversation'] },
        { id: 'nexus-core-04', name: 'NexusAI Core-04', description: 'Knowledge specialist (33.4M params)', capabilities: ['knowledge', 'conversation'] },
        { id: 'nexus-medium', name: 'NexusAI Medium', description: 'Medium model (2.4M params)', capabilities: ['conversation'] }
      ];
      return reply.send({ data: models, note: 'Static fallback - API error' });
    }
  });

  /**
   * GET /api/v1/usage
   * Get API usage statistics
   */
  app.get('/api/v1/usage', async (request: FastifyRequest, reply: FastifyReply) => {
    const keyInfo = await authenticateRequest(request, reply);
    if (reply.raw.statusCode === 401) return; // Authentication failed

    try {
      const result = await db.query(
        `SELECT model_id, endpoint, COUNT(*) as requests, SUM(total_tokens) as total_tokens
         FROM nexus.api_usage
         WHERE api_key_id = $1
         GROUP BY model_id, endpoint`,
        [keyInfo.key_id]
      );

      return reply.send({ usage: result.rows });
    } catch (error) {
      console.error('[Public API] Usage error:', error);
      return reply.status(500).send({ error: 'Failed to get usage' });
    }
  });
}
