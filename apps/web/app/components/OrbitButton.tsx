'use client';

/**
 * Orbit Button Component
 *
 * Dedicated button for starting Orbit Live Voice conversation sessions.
 * Uses microphone capture for audio input.
 *
 * NOTE: This component provides microphone capture only.
 * ASR (Speech-to-Text) and TTS (Text-to-Speech) are NOT implemented.
 * This is a foundation component for future voice capabilities.
 *
 * @component
 */

import { useState } from 'react';
import { Orbit } from 'lucide-react';

interface OrbitButtonProps {
  /** Callback when voice session is started */
  onStartSession?: () => void;
  /** Callback when voice session is ended */
  onEndSession?: () => void;
  /** Whether the button is disabled */
  disabled?: boolean;
  /** Controlled active state; falls back to internal toggle when omitted */
  isActive?: boolean;
}

export function OrbitButton({
  onStartSession,
  onEndSession,
  disabled = false,
  isActive: isActiveProp,
}: OrbitButtonProps) {
  const [internalActive, setInternalActive] = useState(false);
  const isActive = isActiveProp ?? internalActive;

  const handleClick = () => {
    if (disabled) return;

    setInternalActive(!isActive);
    if (isActive) {
      onEndSession?.();
    } else {
      onStartSession?.();
    }
  };

  return (
    <button
      onClick={handleClick}
      disabled={disabled}
      className={`orbit-button ${isActive ? 'active' : ''}`}
      title={isActive ? 'End Orbit Session' : 'Start Orbit'}
      aria-label={isActive ? 'End Orbit Session' : 'Start Orbit'}
      aria-pressed={isActive}
    >
      <Orbit size={20} className={isActive ? 'animate-spin' : ''} />
      <span className="orbit-button-label">
        {isActive ? 'End' : 'Orbit'}
      </span>
    </button>
  );
}
