/**
 * AI Orchestration Routes
 *
 * Handles AI inference requests using the IntelligenceEngine
 * Requires authentication for user conversations, allows guest mode
 */

import type { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';
import { authMiddleware, optionalAuthMiddleware } from '../middleware/auth.js';
import { intelligenceEngine } from '../intelligence-engine.js';
import crypto from 'crypto';

// Define SafetyMode locally for Phase 1
type SafetyMode = 'NORMAL' | 'WELLNESS_REDIRECT' | 'SAFETY_ESCALATION' | 'BLOCKED';

interface ChatRequest {
  message: string;
  conversationId?: string;
  context?: any[];
  modelId?: string; // Optional model selection for testing
  attachments?: Array<{ name: string; type: string; size: number; key?: string }>;
}

interface ChatResponse {
  response: string;
  conversationId?: string;
  messageId?: string;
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

export async function aiRoutes(app: FastifyInstance) {
  /**
   * POST /api/v1/ai/chat
   * Send a message to the AI and get a response
   * Uses optional auth - works for both guest and authenticated users
   * Routes through IntelligenceEngine for full orchestration
   */
  app.post(
    '/api/v1/ai/chat',
    { preHandler: optionalAuthMiddleware },
    async (request: FastifyRequest, reply: FastifyReply) => {
      const accountId = request.accountId || 'guest';
      const body = request.body as ChatRequest;
      const { message, conversationId, context, modelId, attachments } = body;

      if (!message) {
        return reply.status(400).send({ error: 'Message is required' });
      }

      try {
        const startTime = Date.now();

        // Build context for IntelligenceEngine
        const contextEntry: Record<string, unknown> = {
          message,
          conversation_id: conversationId || crypto.randomUUID(),
          user_id: accountId,
          history: context || [], // Pass conversation history for context awareness
          ...(context || {}),
        };

        // Add attachment metadata to context if present
        if (attachments && attachments.length > 0) {
          contextEntry.attachments = attachments;
        }

        const requestContext = [contextEntry];

        // Determine safety mode (NORMAL for guest, configurable for authenticated)
        const safetyMode: SafetyMode = accountId !== 'guest' ? 'NORMAL' : 'NORMAL';

        // Create ModelRequest for IntelligenceEngine
        const modelRequest = {
          operation: 'chat' as const,
          accountId,
          safetyMode,
          context: requestContext,
          modelId, // Pass model selection to ML service
        };

        // Call Python Stage C7 API if available, otherwise use IntelligenceEngine
        const pythonApiUrl = process.env.PYTHON_API_URL || 'http://localhost:8003';
        const internalApiKey = process.env.INTERNAL_API_KEY || 'nexus-internal-key';

        let response;
        if (modelId || accountId === 'guest') {
          // Stage C7 accepts no model id and requires a real account UUID, so
          // explicit selections and guest chats go straight to the native ML
          // brain. Auto mode for authenticated users still tries C7 first.
          console.log(
            modelId
              ? `[AI] Explicit model selection "${modelId}" — routing directly to IntelligenceEngine`
              : '[AI] Guest chat — routing directly to IntelligenceEngine'
          );
          response = await intelligenceEngine.respond(modelRequest);
        } else {
          try {
            // Try Python API with authenticated account_id and HMAC signature
            const signedHeaders = createSignedHeaders(accountId);

            const pythonResponse = await fetch(`${pythonApiUrl}/tasks`, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json',
                'X-Internal-API-Key': internalApiKey,
                ...signedHeaders
              },
              body: JSON.stringify({
                task_description: message,
                capability_required: 'conversation'
              })
            });

            if (pythonResponse.ok) {
              const pythonData = await pythonResponse.json();
              const c7Text = typeof pythonData.response === 'string' ? pythonData.response.trim() : '';
              if (pythonData.success === false || !c7Text) {
                // Stage C7 failed or produced no model text. Do not surface an
                // empty/canned reply; route to the native ML brain explicitly.
                console.log('[AI] Stage C7 produced no model answer, using IntelligenceEngine');
                response = await intelligenceEngine.respond(modelRequest);
              } else {
                response = pythonData.response;
                console.log(`[AI] Response from Python API in ${Date.now() - startTime}ms`);
              }
            } else {
              console.log(`[AI] Python API returned ${pythonResponse.status}, falling back to IntelligenceEngine`);
              // Fallback to IntelligenceEngine
              response = await intelligenceEngine.respond(modelRequest);
            }
          } catch (pythonError) {
            console.log(`[AI] Python API unavailable, using IntelligenceEngine:`, pythonError);
            response = await intelligenceEngine.respond(modelRequest);
          }
        }

        const latencyMs = Date.now() - startTime;

        console.log(`[AI] Response generated in ${latencyMs}ms via IntelligenceEngine`);

        // Cleanup temporary attachments after processing
        if (attachments && attachments.length > 0) {
          for (const attachment of attachments) {
            if (attachment.key) {
              try {
                await fetch(`${process.env.API_URL || 'http://localhost:4000'}/api/storage/temporary/${attachment.key}`, {
                  method: 'DELETE',
                });
                console.log('[AI] Cleaned up temporary attachment:', attachment.key);
              } catch (cleanupError) {
                console.error('[AI] Failed to cleanup temporary attachment:', attachment.key, cleanupError);
              }
            }
          }
        }

        return reply.send({
          response: response.text,
          conversationId:
            conversationId || requestContext[0]?.conversation_id || crypto.randomUUID(),
          messageId: crypto.randomUUID(),
          latencyMs,
          provider: response.providerAlias,
          responseSource: response.responseSource ?? null,
          rejectionReason: response.rejectionReason ?? null,
          intent: response.intent ?? null,
          modelUsed: response.modelUsed ?? null,
          neuralRan: response.neuralRan ?? null,
          contextInfo: response.contextInfo,
          executionRecord: response.executionRecord ?? null,
          error: response.error ?? null, // Pass error details to frontend
        });
      } catch (error) {
        console.error('[AI] IntelligenceEngine error:', error);

        if (error instanceof Error) {
          // Handle specific error types
          if (error.message.includes('unavailable') || error.message.includes('timeout')) {
            return reply.status(503).send({ error: 'AI service unavailable' });
          }
          if (error.message.includes('empty')) {
            return reply.status(502).send({ error: 'AI generated empty response' });
          }
          if (error.message.startsWith('NEURAL_')) {
            return reply.status(502).send({ error: error.message.replace('NEURAL_', '') });
          }
        }

        return reply.status(500).send({ error: 'AI processing failed' });
      }
    },
  );

  /**
   * GET /api/v1/ai/health
   * Check if AI service is available
   */
  app.get('/api/v1/ai/health', async (request: FastifyRequest, reply: FastifyReply) => {
    try {
      const aiServiceUrl = process.env.AI_SERVICE_URL || 'http://127.0.0.1:8000';
      const response = await fetch(`${aiServiceUrl}/health`, {
        method: 'GET',
      });

      const isHealthy = response.ok;
      return reply.send({
        status: isHealthy ? 'healthy' : 'unhealthy',
        service: aiServiceUrl,
      });
    } catch (error) {
      console.error('[AI] Health check error:', error);
      return reply.status(503).send({
        status: 'unhealthy',
        error: 'AI service unreachable',
      });
    }
  });
}
