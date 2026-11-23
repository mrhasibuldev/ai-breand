/**
 * Voice Interface Package
 * 
 * Exports interfaces and implementation for NexusAI Live Voice system.
 * 
 * Note: ASR and TTS model implementations are BLOCKED by hardware (requires 32GB RAM + RTX 3080 GPU).
 * Audio pipeline (capture/playback) is implemented and functional.
 */

export * from './voice-interface';
export * from './audio-pipeline';
