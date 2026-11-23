'use client';

/**
 * Live Voice Button Component
 *
 * Dedicated button for starting Live Voice conversation sessions.
 * Uses microphone capture for audio input.
 *
 * NOTE: This component provides microphone capture only.
 * ASR (Speech-to-Text) and TTS (Text-to-Speech) are NOT implemented.
 * This is a foundation component for future voice capabilities.
 *
 * @component
 */

import { useState } from 'react';
import { Mic, MicOff } from 'lucide-react';

interface LiveVoiceButtonProps {
  /** Callback when voice session is started */
  onStartSession?: () => void;
  /** Callback when voice session is ended */
  onEndSession?: () => void;
  /** Whether the button is disabled */
  disabled?: boolean;
}

export function LiveVoiceButton({
  onStartSession,
  onEndSession,
  disabled = false,
}: LiveVoiceButtonProps) {
  const [isActive, setIsActive] = useState(false);

  const handleClick = () => {
    if (disabled) return;

    if (isActive) {
      setIsActive(false);
      onEndSession?.();
    } else {
      setIsActive(true);
      onStartSession?.();
    }
  };

  return (
    <button
      onClick={handleClick}
      disabled={disabled}
      className={`live-voice-button ${isActive ? 'active' : ''}`}
      title={isActive ? 'End Voice Session' : 'Start Voice Session'}
      aria-label={isActive ? 'End Voice Session' : 'Start Voice Session'}
      aria-pressed={isActive}
    >
      {isActive ? <MicOff size={20} /> : <Mic size={20} />}
      <span className="live-voice-button-label">
        {isActive ? 'End Voice' : 'Live Voice'}
      </span>
    </button>
  );
}
