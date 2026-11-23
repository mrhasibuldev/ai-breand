/**
 * NexusAI Model Interface
 * 
 * Standardized interface for loading and invoking compatible NexusAI models.
 * This enables multi-model architecture without requiring frontend changes.
 */

export interface ModelCapabilities {
  languages: string[];
  maxSequenceLength: number;
  supportsStreaming: boolean;
  specialization?: 'general' | 'reasoning' | 'math' | 'knowledge' | 'asr' | 'tts';
}

export interface ResourceRequirements {
  ramMB: number;
  vramMB?: number;
  cpuCores: number;
  diskMB: number;
}

export interface ModelMetadata {
  id: string;
  name: string;
  version: string;
  architecture: string;
  parameters: number;
  checkpointPath: string;
  checkpointSha256: string;
  tokenizerPath: string;
  capabilities: ModelCapabilities;
  resourceRequirements: ResourceRequirements;
  status: 'available' | 'loading' | 'loaded' | 'unloaded' | 'error';
  lastUsed?: Date;
}

export interface GenerationOptions {
  maxTokens?: number;
  temperature?: number;
  topK?: number;
  topP?: number;
  stopSequences?: string[];
  returnProvenance?: boolean;
}

export interface GenerationResult {
  text: string;
  modelUsed: string;
  source: 'NEURAL_MODEL' | 'DETERMINISTIC_HANDLER' | 'TOOL' | 'FALLBACK' | 'TEMPLATE';
  provenance?: {
    checkpoint: string;
    sha256: string;
    step?: number;
    epoch?: number;
  };
  latencyMs: number;
}

/**
 * Standardized interface for all NexusAI models
 */
export interface NexusAIModel {
  /**
   * Generate text from a prompt
   */
  generate(prompt: string, options?: GenerationOptions): Promise<GenerationResult>;

  /**
   * Get model capabilities
   */
  getCapabilities(): ModelCapabilities;

  /**
   * Get resource requirements
   */
  getResourceRequirements(): ResourceRequirements;

  /**
   * Get model metadata
   */
  getMetadata(): ModelMetadata;

  /**
   * Load model into memory
   */
  load(): Promise<void>;

  /**
   * Unload model from memory
   */
  unload(): Promise<void>;

  /**
   * Check if model is loaded
   */
  isLoaded(): boolean;
}
