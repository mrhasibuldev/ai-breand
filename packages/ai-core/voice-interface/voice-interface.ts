/**
 * Voice Interface Types
 * 
 * Type definitions for NexusAI Live Voice system.
 * These interfaces enable voice integration without external AI dependencies.
 */

export type VoiceState = 'IDLE' | 'LISTENING' | 'THINKING' | 'SPEAKING' | 'INTERRUPTED' | 'ERROR';

export interface VoiceProfile {
  id: string;
  name: string;
  language: 'bengali' | 'english' | 'bilingual';
  gender?: 'male' | 'female' | 'neutral';
  speakingSpeed: number; // 0.5 to 2.0
  pitch: number; // 0.5 to 2.0
  modelId: string; // TTS model to use
  isCustom: boolean;
  requiresConsent: boolean;
}

export interface AudioConfig {
  sampleRate: number;
  channelCount: number;
  bufferSize: number;
}

export interface ASRResult {
  text: string;
  confidence: number;
  language: string;
  durationMs: number;
}

export interface TTSResult {
  audioBlob: Blob;
  durationMs: number;
  profileId: string;
}

export interface VoiceSession {
  id: string;
  state: VoiceState;
  conversationId: string;
  voiceProfileId: string;
  startTime: Date;
  endTime?: Date;
  lastActivity?: Date;
}

/**
 * ASR (Automatic Speech Recognition) Interface
 * Independent NexusAI ASR model interface
 */
export interface NexusAIASR {
  /**
   * Convert audio to text
   */
  transcribe(audioBlob: Blob, options?: { language?: string }): Promise<ASRResult>;

  /**
   * Check if ASR model is available
   */
  isAvailable(): boolean;

  /**
   * Get supported languages
   */
  getSupportedLanguages(): string[];
}

/**
 * TTS (Text-to-Speech) Interface
 * Independent NexusAI TTS model interface
 */
export interface NexusAITTS {
  /**
   * Convert text to speech
   */
  synthesize(text: string, profile: VoiceProfile): Promise<TTSResult>;

  /**
   * Check if TTS model is available
   */
  isAvailable(): boolean;

  /**
   * Get available voice profiles
   */
  getAvailableProfiles(): VoiceProfile[];
}

/**
 * Voice Session Manager Interface
 */
export interface VoiceSessionManager {
  /**
   * Start a voice session
   */
  startSession(conversationId: string, profileId: string): Promise<VoiceSession>;

  /**
   * End a voice session
   */
  endSession(sessionId: string): Promise<void>;

  /**
   * Get active session
   */
  getActiveSession(): VoiceSession | null;

  /**
   * Update session state
   */
  updateState(state: VoiceState): void;

  /**
   * Handle interruption
   */
  interrupt(): Promise<void>;
}
