'use client';

/**
 * Orbit Session Overlay - Full-Screen Cosmic Voice Experience
 *
 * Full-screen immersive voice session interface with Universe Orb.
 * Provides audio capture, visual feedback, and session controls.
 *
 * NOTE: Uses browser-native SpeechRecognition (may use browser vendor speech
 * service) and speechSynthesis for voice I/O when available.
 *
 * @component
 */

import { useEffect, useState } from 'react';
import { X, Mic, MicOff, Volume2, VolumeX } from 'lucide-react';
import { UniverseCanvas } from './UniverseCanvas';

interface VoiceSessionOverlayProps {
  /** Current voice session state */
  state: 'IDLE' | 'REQUESTING_PERMISSION' | 'LISTENING' | 'PROCESSING' | 'THINKING' | 'SPEAKING' | 'INTERRUPTED' | 'ERROR' | 'SESSION_ENDED';
  /** Error message if any */
  errorMessage?: string;
  /** Callback to end session */
  onEndSession: () => void;
  /** Callback to interrupt */
  onInterrupt?: () => void;
  /** Callback when microphone mute toggles */
  onMicMute?: (muted: boolean) => void;
  /** Callback when speaker mute toggles */
  onSpeakerMute?: (muted: boolean) => void;
}

export function VoiceSessionOverlay({
  state,
  errorMessage,
  onEndSession,
  onInterrupt,
  onMicMute,
  onSpeakerMute,
}: VoiceSessionOverlayProps) {
  const [isMuted, setIsMuted] = useState(false);
  const [isSpeakerMuted, setIsSpeakerMuted] = useState(false);

  // Prevent body scroll when overlay is active
  useEffect(() => {
    if (state !== 'IDLE' && state !== 'SESSION_ENDED') {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }

    return () => {
      document.body.style.overflow = '';
    };
  }, [state]);

  if (state === 'IDLE' || state === 'SESSION_ENDED') {
    return null;
  }

  const getStateLabel = () => {
    switch (state) {
      case 'REQUESTING_PERMISSION':
        return 'Requesting Microphone Permission...';
      case 'LISTENING':
        return 'Listening...';
      case 'PROCESSING':
        return 'Processing...';
      case 'THINKING':
        return 'Thinking...';
      case 'SPEAKING':
        return 'Speaking...';
      case 'INTERRUPTED':
        return 'Interrupted';
      case 'ERROR':
        return 'Error';
      default:
        return '';
    }
  };

  return (
    <div className="orbit-session-overlay">
      {/* Cosmic Background */}
      <div className="orbit-cosmic-background" />

      {/* Close Button */}
      <button
        className="orbit-close-button"
        onClick={onEndSession}
        aria-label="End Orbit session"
      >
        <X size={28} />
      </button>

      {/* Main Content */}
      <div className="orbit-session-content">
        {/* Universe Orb - Centered */}
        <div className="orbit-orb-container">
          <UniverseCanvas state={state} />
        </div>

        {/* State Label */}
        <div className="orbit-state-label">
          {getStateLabel()}
        </div>

        {/* Error Message */}
        {errorMessage && (
          <div className="orbit-error-message">
            {errorMessage}
          </div>
        )}

        {/* Audio Controls */}
        <div className="orbit-audio-controls">
          {/* Microphone Mute */}
          <button
            className="orbit-control-button"
            onClick={() => { const m = !isMuted; setIsMuted(m); onMicMute?.(m); }}
            aria-label={isMuted ? 'Unmute microphone' : 'Mute microphone'}
            title={isMuted ? 'Unmute' : 'Mute'}
          >
            {isMuted ? <MicOff size={24} /> : <Mic size={24} />}
          </button>

          {/* Speaker Mute */}
          <button
            className="orbit-control-button"
            onClick={() => { const m = !isSpeakerMuted; setIsSpeakerMuted(m); onSpeakerMute?.(m); }}
            aria-label={isSpeakerMuted ? 'Unmute speaker' : 'Mute speaker'}
            title={isSpeakerMuted ? 'Unmute' : 'Mute'}
          >
            {isSpeakerMuted ? <VolumeX size={24} /> : <Volume2 size={24} />}
          </button>

          {/* Interrupt Button */}
          {state === 'SPEAKING' && onInterrupt && (
            <button
              className="orbit-control-button orbit-interrupt-button"
              onClick={onInterrupt}
              aria-label="Interrupt"
            >
              Interrupt
            </button>
          )}
        </div>

        {/* Note about ASR/TTS */}
        <div className="orbit-session-note">
          <small>
            Voice uses your browser's speech services. Audio capture stops when you close Orbit.
          </small>
        </div>
      </div>
    </div>
  );
}
