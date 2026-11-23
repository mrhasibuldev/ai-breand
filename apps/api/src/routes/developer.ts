/**
 * Developer Routes
 *
 * API endpoints for the Developer Platform.
 * Provides model status and platform information.
 *
 * NOTE: This is a read-only endpoint. No model modification is allowed.
 */

import { FastifyInstance, FastifyRequest, FastifyReply } from 'fastify';

export async function developerRoutes(fastify: FastifyInstance) {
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
}
