/**
 * 2050 Universe Visual Interface Types
 * 
 * Type definitions for NexusAI 2050 Universe visual experience.
 * This enables the futuristic visual system without external dependencies.
 */

export type VisualState = 'IDLE' | 'LISTENING' | 'THINKING' | 'SPEAKING' | 'INTERRUPTED';

export type QualityLevel = 'LOW' | 'MEDIUM' | 'HIGH';

export interface VisualConfig {
  quality: QualityLevel;
  particleCount: number;
  galaxyCount: number;
  targetFPS: number;
  useWebGL: boolean;
  usePostProcessing: boolean;
}

export interface GalaxyConfig {
  id: string;
  position: { x: number; y: number; z: number };
  rotationSpeed: number;
  orbitRadius: number;
  orbitSpeed: number;
  size: number;
  color: string;
}

export interface ParticleConfig {
  position: { x: number; y: number; z: number };
  velocity: { x: number; y: number; z: number };
  size: number;
  color: string;
  opacity: number;
}

export interface SphereConfig {
  position: { x: number; y: number; z: number };
  radius: number;
  pulseIntensity: number;
  color: string;
  glowIntensity: number;
}

/**
 * Visual State Controller Interface
 */
export interface VisualStateController {
  /**
   * Set the current visual state
   */
  setState(state: VisualState): void;

  /**
   * Get the current visual state
   */
  getState(): VisualState;

  /**
   * Update visual parameters based on audio activity
   */
  updateFromAudio(audioLevel: number, frequency: number): void;

  /**
   * Detect hardware capabilities and auto-select quality
   */
  autoDetectQuality(): QualityLevel;

  /**
   * Set quality level manually
   */
  setQuality(level: QualityLevel): void;

  /**
   * Get current configuration
   */
  getConfig(): VisualConfig;
}

/**
 * Quality presets for different hardware levels
 */
export const QUALITY_PRESETS: Record<QualityLevel, VisualConfig> = {
  LOW: {
    quality: 'LOW',
    particleCount: 1000,
    galaxyCount: 50,
    targetFPS: 30,
    useWebGL: false, // Canvas 2D fallback
    usePostProcessing: false,
  },
  MEDIUM: {
    quality: 'MEDIUM',
    particleCount: 5000,
    galaxyCount: 200,
    targetFPS: 60,
    useWebGL: true,
    usePostProcessing: false,
  },
  HIGH: {
    quality: 'HIGH',
    particleCount: 20000,
    galaxyCount: 1000,
    targetFPS: 60,
    useWebGL: true,
    usePostProcessing: true,
  },
};
