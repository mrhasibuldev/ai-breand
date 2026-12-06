'use client';

/**
 * Voice Session Manager
 *
 * Manages state for Live Voice conversation sessions.
 * Handles microphone permission, audio capture, browser-native speech
 * recognition (ASR) and speech synthesis (TTS), plus session lifecycle.
 *
 * NOTE: ASR/TTS use browser-native Web Speech APIs when available.
 * SpeechRecognition may rely on the browser vendor's speech service;
 * speechSynthesis uses the OS/browser voices. No third-party AI API is used.
 *
 * @component
 */

import { useState, useRef, useCallback } from 'react';

export type VoiceSessionState =
  | 'IDLE'
  | 'REQUESTING_PERMISSION'
  | 'LISTENING'
  | 'PROCESSING'
  | 'THINKING'
  | 'SPEAKING'
  | 'INTERRUPTED'
  | 'ERROR'
  | 'SESSION_ENDED';

interface VoiceSessionManagerProps {
  /** Callback when session state changes */
  onStateChange?: (state: VoiceSessionState) => void;
  /** Callback when error occurs */
  onError?: (error: Error) => void;
  /** Callback with final speech transcript */
  onTranscript?: (text: string) => void;
}

type SpeechRecognitionLike = {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((event: { error?: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
};

function getSpeechRecognition(): (new () => SpeechRecognitionLike) | null {
  if (typeof window === 'undefined') return null;
  const w = window as unknown as Record<string, unknown>;
  return (w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null) as
    | (new () => SpeechRecognitionLike)
    | null;
}

export function VoiceSessionManager({
  onStateChange,
  onError,
  onTranscript,
}: VoiceSessionManagerProps) {
  const [state, setState] = useState<VoiceSessionState>('IDLE');
  const [errorMessage, setErrorMessage] = useState<string>('');

  const mediaStreamRef = useRef<MediaStream | null>(null);
  const audioContextRef = useRef<AudioContext | null>(null);
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);
  const speakingRef = useRef(false);
  const micMutedRef = useRef(false);
  const speakerMutedRef = useRef(false);

  const setStateWithCallback = useCallback((newState: VoiceSessionState) => {
    setState(newState);
    onStateChange?.(newState);
  }, [onStateChange]);

  /** Short two-tone activation sound ("ting-ting"), synthesized locally. */
  const playActivationSound = useCallback(() => {
    const ctx = audioContextRef.current;
    if (!ctx) return;
    try {
      const now = ctx.currentTime;
      [880, 1174.66].forEach((freq, i) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.value = freq;
        const start = now + i * 0.12;
        gain.gain.setValueAtTime(0.0001, start);
        gain.gain.exponentialRampToValueAtTime(0.15, start + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.35);
        osc.connect(gain).connect(ctx.destination);
        osc.start(start);
        osc.stop(start + 0.4);
      });
    } catch {
      // Audio playback blocked or failed — non-fatal
    }
  }, []);

  const startRecognition = useCallback(() => {
    const Ctor = getSpeechRecognition();
    if (!Ctor) {
      setErrorMessage('Speech recognition is not supported in this browser.');
      return;
    }
    try {
      const recognition = new Ctor();
      recognition.lang = navigator.language || 'en-US';
      recognition.continuous = false;
      recognition.interimResults = false;
      recognition.onresult = (event) => {
        const transcript = Array.from(event.results)
          .map((r) => r[0]?.transcript ?? '')
          .join(' ')
          .trim();
        if (transcript) {
          setStateWithCallback('PROCESSING');
          onTranscript?.(transcript);
        } else {
          setStateWithCallback('LISTENING');
        }
      };
      recognition.onerror = (event) => {
        if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
          setErrorMessage('Microphone or speech service permission was denied.');
          setStateWithCallback('ERROR');
          onError?.(new Error('Speech recognition permission denied'));
        } else if (event.error !== 'no-speech' && event.error !== 'aborted') {
          setErrorMessage(`Speech recognition error: ${event.error ?? 'unknown'}`);
          setStateWithCallback('ERROR');
        } else {
          setStateWithCallback('LISTENING');
        }
      };
      recognition.onend = () => {
        // Restart listening only if still in a listening-ish state and session active
        if (state === 'LISTENING' || state === 'PROCESSING') {
          try { recognition.start(); } catch { /* already started */ }
        }
      };
      recognitionRef.current = recognition;
      recognition.start();
    } catch (err) {
      console.error('[VoiceSessionManager] SpeechRecognition failed:', err);
      setErrorMessage('Failed to start speech recognition.');
    }
  }, [onTranscript, onError, setStateWithCallback, state]);

  const startSession = useCallback(async () => {
    try {
      setStateWithCallback('REQUESTING_PERMISSION');
      setErrorMessage('');

      // Check if mediaDevices API is available (requires secure context in modern browsers)
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Microphone access requires HTTPS or localhost secure context');
      }

      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaStreamRef.current = stream;

      const audioContext = new (window.AudioContext ||
        (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext)();
      audioContextRef.current = audioContext;
      if (audioContext.state === 'suspended') {
        await audioContext.resume().catch(() => undefined);
      }

      setStateWithCallback('LISTENING');
      playActivationSound();
      startRecognition();
    } catch (error) {
      const err = error as Error;
      console.error('[VoiceSessionManager] Failed to start session:', err);
      setErrorMessage(err.message || 'Failed to access microphone');
      setStateWithCallback('ERROR');
      onError?.(err);
    }
  }, [setStateWithCallback, onError, playActivationSound, startRecognition]);

  const endSession = useCallback(() => {
    try { recognitionRef.current?.abort(); } catch { /* noop */ }
    recognitionRef.current = null;
    try { window.speechSynthesis?.cancel(); } catch { /* noop */ }
    speakingRef.current = false;

    if (mediaStreamRef.current) {
      mediaStreamRef.current.getTracks().forEach((track) => track.stop());
      mediaStreamRef.current = null;
    }
    if (audioContextRef.current) {
      audioContextRef.current.close();
      audioContextRef.current = null;
    }

    setStateWithCallback('SESSION_ENDED');
    setErrorMessage('');
  }, [setStateWithCallback]);

  /** Speak text via browser TTS. No-op if session ended or TTS unavailable. */
  const speak = useCallback((text: string) => {
    if (speakerMutedRef.current) return;
    if (typeof window === 'undefined' || !window.speechSynthesis) return;
    const clean = text.replace(/[*_`#>\[\]()]/g, ' ').replace(/\s+/g, ' ').trim();
    if (!clean) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(clean.slice(0, 1200));
      utterance.lang = navigator.language || 'en-US';
      utterance.rate = 1;
      speakingRef.current = true;
      setStateWithCallback('SPEAKING');
      utterance.onend = () => {
        speakingRef.current = false;
        setStateWithCallback('LISTENING');
      };
      utterance.onerror = () => {
        speakingRef.current = false;
        setStateWithCallback('LISTENING');
      };
      window.speechSynthesis.speak(utterance);
    } catch {
      speakingRef.current = false;
      setStateWithCallback('LISTENING');
    }
  }, [setStateWithCallback]);

  const stopSpeaking = useCallback(() => {
    try { window.speechSynthesis?.cancel(); } catch { /* noop */ }
    speakingRef.current = false;
    setStateWithCallback('LISTENING');
  }, [setStateWithCallback]);

  /** Mute/unmute microphone: disables capture tracks and pauses/resumes ASR. */
  const setMicMuted = useCallback((muted: boolean) => {
    micMutedRef.current = muted;
    mediaStreamRef.current?.getAudioTracks().forEach((t) => { t.enabled = !muted; });
    if (muted) {
      try { recognitionRef.current?.abort(); } catch { /* noop */ }
    } else if (state === 'LISTENING') {
      try { recognitionRef.current?.start(); } catch { /* noop */ }
    }
  }, [state]);

  /** Mute/unmute speaker: cancels current speech and gates future speak() calls. */
  const setSpeakerMuted = useCallback((muted: boolean) => {
    speakerMutedRef.current = muted;
    if (muted) {
      try { window.speechSynthesis?.cancel(); } catch { /* noop */ }
      speakingRef.current = false;
      setStateWithCallback('LISTENING');
    }
  }, [setStateWithCallback]);

  const transitionToThinking = useCallback(() => {
    setStateWithCallback('THINKING');
  }, [setStateWithCallback]);

  const transitionToSpeaking = useCallback(() => {
    setStateWithCallback('SPEAKING');
  }, [setStateWithCallback]);

  const transitionToListening = useCallback(() => {
    setStateWithCallback('LISTENING');
  }, [setStateWithCallback]);

  const interrupt = useCallback(() => {
    try { window.speechSynthesis?.cancel(); } catch { /* noop */ }
    speakingRef.current = false;
    try { recognitionRef.current?.stop(); } catch { /* noop */ }
    setStateWithCallback('INTERRUPTED');
    // Return to listening shortly after interruption
    setTimeout(() => {
      setStateWithCallback('LISTENING');
      try { recognitionRef.current?.start(); } catch { /* noop */ }
    }, 400);
  }, [setStateWithCallback]);

  const cleanup = useCallback(() => {
    endSession();
  }, [endSession]);

  return {
    state,
    errorMessage,
    startSession,
    endSession,
    speak,
    stopSpeaking,
    setMicMuted,
    setSpeakerMuted,
    transitionToThinking,
    transitionToSpeaking,
    transitionToListening,
    interrupt,
    cleanup,
  };
}
