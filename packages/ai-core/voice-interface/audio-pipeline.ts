/**
 * Audio Pipeline Implementation
 * 
 * Real implementation of audio capture and playback pipeline.
 * This handles microphone input and speaker output without requiring ASR/TTS models.
 * 
 * Note: ASR and TTS are BLOCKED by hardware (requires 32GB RAM + RTX 3080 GPU).
 * This pipeline provides the audio infrastructure that would connect to ASR/TTS when available.
 */

export type AudioState = 'IDLE' | 'LISTENING' | 'TRANSCRIBING' | 'THINKING' | 'SPEAKING' | 'INTERRUPTED' | 'PAUSED' | 'ERROR';

export interface AudioPipelineConfig {
  sampleRate: number;
  channels: number;
  bufferSize: number;
  autoGainControl: boolean;
  echoCancellation: boolean;
  noiseSuppression: boolean;
}

const DEFAULT_CONFIG: AudioPipelineConfig = {
  sampleRate: 44100,
  channels: 1,
  bufferSize: 4096,
  autoGainControl: true,
  echoCancellation: true,
  noiseSuppression: true,
};

/**
 * Audio Pipeline for capture and playback
 */
export class AudioPipeline {
  private audioContext: AudioContext | null = null;
  private mediaStream: MediaStream | null = null;
  private audioSource: MediaStreamAudioSourceNode | null = null;
  private audioWorklet: AudioWorkletNode | null = null;
  private processor: ScriptProcessorNode | null = null;
  private audioBuffers: Float32Array[] = [];
  private currentState: AudioState = 'IDLE';
  private config: AudioPipelineConfig;
  private recordingStartTime: number = 0;
  private audioElement: HTMLAudioElement | null = null;
  private playbackSource: AudioBufferSourceNode | null = null;

  constructor(config?: Partial<AudioPipelineConfig>) {
    this.config = { ...DEFAULT_CONFIG, ...config };
  }

  /**
   * Initialize audio context
   */
  async initialize(): Promise<void> {
    try {
      this.audioContext = new (window.AudioContext || (window as any).webkitAudioContext)({
        sampleRate: this.config.sampleRate,
      });
      console.log('[AudioPipeline] Audio context initialized');
    } catch (error) {
      console.error('[AudioPipeline] Failed to initialize audio context:', error);
      throw new Error('Audio context initialization failed');
    }
  }

  /**
   * Request microphone permission and start capturing
   */
  async startCapture(): Promise<void> {
    if (!this.audioContext) {
      await this.initialize();
    }

    try {
      // Request microphone permission
      this.mediaStream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: this.config.sampleRate,
          channelCount: this.config.channels,
          autoGainControl: this.config.autoGainControl,
          echoCancellation: this.config.echoCancellation,
          noiseSuppression: this.config.noiseSuppression,
        },
      });

      if (!this.audioContext) {
        throw new Error('Audio context not initialized');
      }

      // Create audio source from media stream
      this.audioSource = this.audioContext.createMediaStreamSource(this.mediaStream);

      // Create processor to capture audio data
      this.processor = this.audioContext.createScriptProcessor(
        this.config.bufferSize,
        this.config.channels,
        this.config.channels
      );

      this.processor.onaudioprocess = (event) => {
        const inputData = event.inputBuffer.getChannelData(0);
        // Copy audio data to buffer
        const buffer = new Float32Array(inputData.length);
        buffer.set(inputData);
        this.audioBuffers.push(buffer);
      };

      // Connect audio graph
      this.audioSource.connect(this.processor);
      this.processor.connect(this.audioContext.destination);

      this.currentState = 'LISTENING';
      this.recordingStartTime = Date.now();
      console.log('[AudioPipeline] Audio capture started');

    } catch (error) {
      console.error('[AudioPipeline] Failed to start capture:', error);
      this.currentState = 'ERROR';
      throw error;
    }
  }

  /**
   * Stop capturing audio
   */
  stopCapture(): void {
    if (this.processor) {
      this.processor.disconnect();
      this.processor = null;
    }

    if (this.audioSource) {
      this.audioSource.disconnect();
      this.audioSource = null;
    }

    if (this.mediaStream) {
      this.mediaStream.getTracks().forEach(track => track.stop());
      this.mediaStream = null;
    }

    this.currentState = 'IDLE';
    console.log('[AudioPipeline] Audio capture stopped');
  }

  /**
   * Get captured audio as Blob
   */
  getCapturedAudio(): Blob | null {
    if (this.audioBuffers.length === 0) {
      return null;
    }

    // Combine all audio buffers
    const totalLength = this.audioBuffers.reduce((sum, buffer) => sum + buffer.length, 0);
    const combinedBuffer = new Float32Array(totalLength);
    let offset = 0;

    for (const buffer of this.audioBuffers) {
      combinedBuffer.set(buffer, offset);
      offset += buffer.length;
    }

    // Convert to WAV format
    const wavBuffer = this.floatToWav(combinedBuffer, this.config.sampleRate, this.config.channels);
    const blob = new Blob([wavBuffer], { type: 'audio/wav' });

    // Clear buffers
    this.audioBuffers = [];

    return blob;
  }

  /**
   * Convert Float32Array to WAV format
   */
  private floatToWav(samples: Float32Array, sampleRate: number, channels: number): ArrayBuffer {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);

    // WAV header
    const writeString = (offset: number, string: string) => {
      for (let i = 0; i < string.length; i++) {
        view.setUint8(offset + i, string.charCodeAt(i));
      }
    };

    writeString(0, 'RIFF');
    view.setUint32(4, 36 + samples.length * 2, true);
    writeString(8, 'WAVE');
    writeString(12, 'fmt ');
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true); // PCM
    view.setUint16(22, channels, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * channels * 2, true);
    view.setUint16(32, channels * 2, true);
    view.setUint16(34, 16, true);
    writeString(36, 'data');
    view.setUint32(40, samples.length * 2, true);

    // Write audio data
    let offset = 44;
    for (let i = 0; i < samples.length; i++) {
      const sample = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7FFF, true);
      offset += 2;
    }

    return buffer;
  }

  /**
   * Play audio (for TTS output)
   */
  async playAudio(audioBlob: Blob): Promise<void> {
    if (!this.audioContext) {
      await this.initialize();
    }

    try {
      // Stop any existing playback
      this.stopPlayback();

      // Create audio element
      this.audioElement = new Audio();
      this.audioElement.src = URL.createObjectURL(audioBlob);

      // Set state to speaking
      this.currentState = 'SPEAKING';

      // Play audio
      await this.audioElement.play();

      // Reset state when playback ends
      this.audioElement.onended = () => {
        this.currentState = 'IDLE';
        if (this.audioElement) {
          URL.revokeObjectURL(this.audioElement.src);
          this.audioElement = null;
        }
      };

      console.log('[AudioPipeline] Audio playback started');

    } catch (error) {
      console.error('[AudioPipeline] Failed to play audio:', error);
      this.currentState = 'ERROR';
      throw error;
    }
  }

  /**
   * Stop audio playback
   */
  stopPlayback(): void {
    if (this.audioElement) {
      this.audioElement.pause();
      this.audioElement.currentTime = 0;
      URL.revokeObjectURL(this.audioElement.src);
      this.audioElement = null;
    }

    if (this.playbackSource) {
      this.playbackSource.stop();
      this.playbackSource = null;
    }

    this.currentState = 'IDLE';
    console.log('[AudioPipeline] Audio playback stopped');
  }

  /**
   * Get current audio state
   */
  getState(): AudioState {
    return this.currentState;
  }

  /**
   * Set audio state
   */
  setState(state: AudioState): void {
    this.currentState = state;
  }

  /**
   * Get recording duration in milliseconds
   */
  getRecordingDuration(): number {
    if (this.currentState !== 'LISTENING') {
      return 0;
    }
    return Date.now() - this.recordingStartTime;
  }

  /**
   * Check if microphone permission is granted
   */
  async checkMicrophonePermission(): Promise<boolean> {
    try {
      const permissionStatus = await navigator.permissions.query({ name: 'microphone' as PermissionName });
      return permissionStatus.state === 'granted';
    } catch (error) {
      console.error('[AudioPipeline] Failed to check microphone permission:', error);
      return false;
    }
  }

  /**
   * Request microphone permission
   */
  async requestMicrophonePermission(): Promise<boolean> {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
      return true;
    } catch (error) {
      console.error('[AudioPipeline] Microphone permission denied:', error);
      return false;
    }
  }

  /**
   * Destroy audio pipeline
   */
  destroy(): void {
    this.stopCapture();
    this.stopPlayback();

    if (this.audioContext) {
      this.audioContext.close();
      this.audioContext = null;
    }

    this.audioBuffers = [];
    console.log('[AudioPipeline] Audio pipeline destroyed');
  }
}

/**
 * Factory function to create an audio pipeline
 */
export function createAudioPipeline(config?: Partial<AudioPipelineConfig>): AudioPipeline {
  return new AudioPipeline(config);
}
