/**
 * Unified Conversation Engine Types
 * 
 * Type definitions for the unified conversation engine that handles
 * both text and voice input through a single system.
 */

export interface ConversationContext {
  conversationId: string;
  messages: ConversationMessage[];
  metadata: ConversationMetadata;
  lastUpdated: Date;
}

export interface ConversationMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  audioUrl?: string; // For voice messages
  transcription?: string; // For voice-to-text
  responseSource?: 'NEURAL_MODEL' | 'DETERMINISTIC_HANDLER' | 'TOOL' | 'FALLBACK' | 'TEMPLATE';
  modelUsed?: string;
  isError?: boolean;
}

export interface ConversationMetadata {
  modelId: string;
  inputType: 'text' | 'voice' | 'mixed';
  language: string;
  contextWindow: number;
  streamingEnabled: boolean;
}

export interface ConversationEngineConfig {
  maxContextLength: number;
  streamingEnabled: boolean;
  timeoutMs: number;
  fallbackEnabled: boolean;
}

export interface GenerationRequest {
  conversationId: string;
  input: string;
  inputType: 'text' | 'voice';
  audioBlob?: Blob; // For voice input
  options?: {
    maxTokens?: number;
    temperature?: number;
    streaming?: boolean;
  };
}

export interface GenerationResponse {
  text: string;
  audioBlob?: Blob; // For TTS output
  conversationId: string;
  messageId: string;
  modelUsed: string;
  source: 'NEURAL_MODEL' | 'DETERMINISTIC_HANDLER' | 'TOOL' | 'FALLBACK' | 'TEMPLATE';
  latencyMs: number;
  provenance?: {
    checkpoint: string;
    sha256: string;
  };
}

/**
 * Unified Conversation Engine Interface
 * Single engine for both text and voice conversations
 */
export interface UnifiedConversationEngine {
  /**
   * Submit text input
   */
  submitTextInput(conversationId: string, message: string): Promise<GenerationResponse>;

  /**
   * Submit voice input (transcribed via ASR)
   */
  submitVoiceInput(conversationId: string, audioBlob: Blob): Promise<GenerationResponse>;

  /**
   * Get conversation context
   */
  getConversationContext(conversationId: string): ConversationContext;

  /**
   * Update conversation context
   */
  updateConversationContext(conversationId: string, context: Partial<ConversationContext>): void;

  /**
   * Start a new conversation
   */
  startConversation(): string;

  /**
   * End a conversation
   */
  endConversation(conversationId: string): void;

  /**
   * Cancel pending request
   */
  cancelPendingRequest(conversationId: string): void;

  /**
   * Get active conversation ID
   */
  getActiveConversationId(): string | null;

  /**
   * Set active conversation ID
   */
  setActiveConversationId(conversationId: string): void;
}
