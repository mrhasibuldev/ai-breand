'use client';

/**
 * Voice Control Component
 *
 * Provides microphone capture and audio playback functionality.
 * Uses browser Web Audio API directly.
 *
 * @component
 */

import { useState, useRef, useEffect } from 'react';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';

/**
 * Voice Control Component
 */
export function VoiceControl() {
  const [isListening, setIsListening] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);

  const handleToggleListening = async () => {
    if (isListening) {
      // Stop listening
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop());
        mediaStreamRef.current = null;
      }
      if (audioContextRef.current) {
        audioContextRef.current.close();
        audioContextRef.current = null;
      }
      setIsListening(false);
    } else {
      // Start listening
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaStreamRef.current = stream;
        audioContextRef.current = new (window.AudioContext || (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext)();
        setIsListening(true);
      } catch (error) {
        // eslint-disable-next-line no-console
        console.error('[VoiceControl] Failed to start listening:', error);
      }
    }
  };

  const handleToggleMute = () => {
    setIsMuted(!isMuted);
  };

  useEffect(() => {
    // Cleanup on unmount
    return () => {
      if (mediaStreamRef.current) {
        mediaStreamRef.current.getTracks().forEach(track => track.stop());
      }
      if (audioContextRef.current) {
        audioContextRef.current.close();
      }
    };
  }, []);

  return (
    <div className="flex items-center gap-2">
      <button
        onClick={handleToggleListening}
        className={`p-2 rounded-full transition-colors ${
          isListening
            ? 'bg-green-500 text-white hover:bg-green-600'
            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
        }`}
        title={isListening ? 'Stop listening' : 'Start listening'}
      >
        {isListening ? <Mic size={20} /> : <MicOff size={20} />}
      </button>

      <button
        onClick={handleToggleMute}
        className={`p-2 rounded-full transition-colors ${
          isMuted
            ? 'bg-red-500 text-white hover:bg-red-600'
            : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
        }`}
        title={isMuted ? 'Unmute' : 'Mute'}
      >
        {isMuted ? <VolumeX size={20} /> : <Volume2 size={20} />}
      </button>
    </div>
  );
}
