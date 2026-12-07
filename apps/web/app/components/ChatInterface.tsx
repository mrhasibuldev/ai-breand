'use client';

/**
 * Chat Interface Component
 *
 * Simple clean chat interface with:
 * - Message history display
 * - Input field for user messages
 * - AI response display
 * - Typing indicator
 * - Supabase persistence
 *
 * @component
 */

import { useState, useRef, useEffect, useMemo, useCallback } from 'react';
import { Send, Zap } from 'lucide-react';
import { ConversationMessage, Conversation } from './conversation-types';
import { useAuth } from './AuthContext';
import { useConversationContext } from './ConversationContext';
import Skeleton from './Skeleton';
import { OrbitButton } from './OrbitButton';
import { VoiceSessionManager, type VoiceSessionState } from './VoiceSessionManager';
import { VoiceSessionOverlay } from './VoiceSessionOverlay';

/**
 * Enhanced provenance label with execution transparency
 */
function provenanceLabel(source: string, modelUsed?: string | null, verificationStatus?: string | null, searchUsed?: boolean): string {
  const parts: string[] = [];
  
  switch (source) {
    case 'NEURAL_MODEL':
      parts.push(modelUsed && modelUsed !== 'none(tool)' ? `Neural: ${modelUsed}` : 'Neural Model');
      break;
    case 'DETERMINISTIC_HANDLER':
      parts.push('Deterministic');
      break;
    case 'TOOL':
      parts.push('Tool');
      break;
    case 'FALLBACK':
      parts.push('Fallback');
      break;
    default:
      parts.push('Unknown');
  }
  
  if (verificationStatus && verificationStatus !== 'VERIFIED') {
    parts.push(`(${verificationStatus})`);
  }
  
  if (searchUsed) {
    parts.push('Search-assisted');
  }
  
  return parts.join(' · ');
}

const NATIVE_FAILURE_SOURCES = new Set([
  'GENERATION_ERROR',
  'MODEL_GENERATION_FAILED',
  'MODEL_UNAVAILABLE',
  'MODEL_LOAD_FAILED',
  'INVALID_MODEL_OUTPUT',
  'GENERATION_TIMEOUT',
  'SAFETY_BLOCKED',
]);

/**
 * A native failure must never be shown as a normal answer. Detect the explicit
 * failure codes and empty text from the ML service.
 */
type NativeFailurePayload = {
  response?: unknown;
  responseSource?: string;
  response_source?: string;
  error?: { code?: string } | null;
  modelUsed?: string;
  model_used?: string;
};

type RegistryModel = {
  id?: string;
  name?: string;
  expected_params?: number;
};

function nativeFailureText(data: NativeFailurePayload, requestedModel?: string): string | null {
  const source = data.responseSource ?? data.response_source ?? '';
  const text = typeof data.response === 'string' ? data.response.trim() : '';
  const failed = Boolean(data.error) || NATIVE_FAILURE_SOURCES.has(source) || !text;
  if (!failed) return null;
  const model = data.modelUsed ?? data.model_used ?? requestedModel ?? '';
  const code = data.error?.code ?? source ?? 'GENERATION_ERROR';
  return `নেটিভ মডেল উত্তর তৈরি করতে পারেনি${model ? ` (${model})` : ''} — ${code}`;
}

/**
 * Chat Interface Component
 */
interface ChatInterfaceProps {
  initialMessage?: string | null;
}

export default function ChatInterface({ initialMessage }: ChatInterfaceProps = {}) {
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [activeRequestId, setActiveRequestId] = useState<string | null>(null);
  const [submissionError, setSubmissionError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const submissionInFlightRef = useRef(false);
  const pendingMessageProcessed = useRef(false);
  const isComposing = useRef(false); // Track IME composition state

  // Local state for guest mode (in-memory only)
  const [guestConversations, setGuestConversations] = useState<Map<string, Conversation>>(
    new Map(),
  );
  const [guestActiveConversationId, setGuestActiveConversationId] = useState<string | null>(null);

  // Voice session state
  const [voiceSessionState, setVoiceSessionState] = useState<VoiceSessionState>('IDLE');
  const [voiceSessionError, setVoiceSessionError] = useState<string>('');

  // Model selector state
  const [selectedModel, setSelectedModel] = useState<string>('auto');
  const [availableModels, setAvailableModels] = useState<Array<{id: string, name: string, params: number}>>([]);

  // Fetch available models from ML service
  useEffect(() => {
    const fetchModels = async () => {
      try {
        const response = await fetch('http://localhost:8000/model/list');
        if (response.ok) {
          const data = await response.json();
          const modelList = (data.models as RegistryModel[]).map((m) => ({
            id: m.id || m.name?.toLowerCase().replace(/\s+/g, '-') || m.name || 'unknown-model',
            name: m.name || 'unknown-model',
            params: m.expected_params || 0
          }));
          setAvailableModels(modelList);
        }
      } catch (error) {
        console.error('[ChatInterface] Failed to fetch models:', error);
      }
    };
    fetchModels();
  }, []);

  // Auth and conversation manager
  const { isAuthenticated } = useAuth();
  const conversationManager = useConversationContext();
  const {
    activeConversationId,
    conversations,
    createConversation,
    addMessage,
    getActiveConversation,
    setConversations,
    loading: conversationLoading,
    messagesLoading,
    setPendingMessage,
  } = conversationManager;
  const previousActiveConversationIdRef = useRef<string | null | undefined>(undefined);

  // Forward declaration to avoid Temporal Dead Zone
  let submitMessage: (message: string, options?: { forceNewConversation?: boolean }) => Promise<void> = async () => {};

  // Voice session manager
  const voiceSession = VoiceSessionManager({
    onStateChange: setVoiceSessionState,
    onError: (error) => setVoiceSessionError(error.message),
    onTranscript: (text) => {
      console.log('[ChatInterface] Voice transcript:', text);
      void submitMessage(text);
    },
  });

  // Handle initial message from homepage navigation
  useEffect(() => {
    if (!initialMessage?.trim() || pendingMessageProcessed.current) return;

    pendingMessageProcessed.current = true;
    console.log('[ChatInterface] Found initialMessage from homepage:', initialMessage);
    console.log('[ChatInterface] isAuthenticated:', isAuthenticated);
    setPendingMessage(null);
    void submitMessage(initialMessage, { forceNewConversation: true });
  }, [initialMessage, isAuthenticated]);

  // Get active conversation (guest if not authenticated)
  const activeConversation = useMemo(() => {
    if (isAuthenticated) {
      return getActiveConversation();
    }
    return guestActiveConversationId ? guestConversations.get(guestActiveConversationId) : null;
  }, [isAuthenticated, getActiveConversation, guestActiveConversationId, guestConversations]);

  /**
   * Auto-scroll to bottom when messages change - use stable dependencies
   */
  const messagesLength = activeConversation?.messages.length || 0;

  useEffect(() => {
    if (activeConversation && messagesLength > 0) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messagesLength, activeConversation]); // Only depends on message count

  /**
   * Reset local state only when an existing conversation is explicitly cleared.
   * Initial mount with no active conversation must not erase a homepage submission.
   */
  useEffect(() => {
    const hadActiveConversation = previousActiveConversationIdRef.current != null;
    previousActiveConversationIdRef.current = activeConversationId;

    if (activeConversationId !== null || !hadActiveConversation) return;

    // Clear input
    setInputValue('');
    setSubmissionError(null);
    // Reset typing state
    setIsTyping(false);
    setActiveRequestId(null);
    // Cancel any pending request
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    console.log('[ChatInterface] Reset local state for New Chat');
  }, [activeConversationId]);

  /**
   * Handle input change with debounced state update
   */
  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInputValue(e.target.value);
  }, []);

  /**
   * Handle message submission
   */
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // If typing, treat as cancel
    if (isTyping) {
      handleCancelRequest();
      return;
    }

    if (!inputValue.trim()) return;
    void submitMessage(inputValue);
  };

  /**
   * Handle guest message (in-memory only, no persistence)
   */
  const handleGuestMessage = async (userMessage: string) => {
    // Prevent duplicate submissions
    if (activeRequestId) {
      console.log('[ChatInterface] Request already active, ignoring duplicate submission');
      return;
    }

    const requestId = `NEXUSAI_REQ_${Date.now()}_${Math.random().toString(36).substring(7)}`;
    setActiveRequestId(requestId);
    setIsTyping(true);
    console.log(`[ChatInterface] Guest request ${requestId}`);

    // Abort previous request if exists
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    // Bounded request timeout — distinct from user-initiated cancellation.
    // API->ML is itself bounded (~10s), so 60s is generous headroom.
    let timedOut = false;
    const aiTimeoutId = setTimeout(() => {
      timedOut = true;
      abortControllerRef.current?.abort();
    }, 60000);

    const userMsg: ConversationMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      content: userMessage,
      timestamp: new Date(),
    };

    // Get conversation history BEFORE updating state (Phase 2)
    const guestConv = guestConversations.get('guest');
    const conversationHistory = guestConv
      ? guestConv.messages.map((msg) => ({
          role: msg.role,
          content: msg.content,
          timestamp: msg.timestamp.toISOString(),
        }))
      : [];

    // Add to guest conversation state
    setGuestConversations((prev) => {
      const guestConvId = 'guest';
      const existing = prev.get(guestConvId);
      if (existing) {
        return new Map(prev).set(guestConvId, {
          ...existing,
          messages: [...existing.messages, userMsg],
          updatedAt: new Date(),
        });
      }
      return new Map(prev).set(guestConvId, {
        id: guestConvId,
        title: 'Guest Chat',
        messages: [userMsg],
        createdAt: new Date(),
        updatedAt: new Date(),
      });
    });
    setGuestActiveConversationId('guest');

    try {
      const response = await fetch('http://localhost:4000/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        credentials: 'include',
        signal: abortControllerRef.current.signal,
        body: JSON.stringify({
          message: userMessage,
          conversationId: 'guest',
          context: conversationHistory, // Send conversation history for context awareness
          modelId: selectedModel !== 'auto' ? selectedModel : undefined, // Pass model selection for testing
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));

        // Distinguish between different error types
        if (response.status === 502) {
          throw new Error('AI service unavailable');
        } else if (response.status === 504) {
          throw new Error('AI service timeout');
        } else if (response.status === 500) {
          throw new Error('Backend server error');
        } else if (response.status === 401) {
          throw new Error('Authentication required');
        } else {
          throw new Error(errorData.error || 'AI service error');
        }
      }

      const data = await response.json();
      console.log(`[ChatInterface] Guest request ${requestId} completed`);

      const failureText = nativeFailureText(data, selectedModel !== 'auto' ? selectedModel : undefined);
      const aiMessage: ConversationMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: failureText ?? data.response,
        timestamp: new Date(),
        isError: failureText !== null,
        responseSource: data.responseSource ?? data.response_source ?? null,
        modelUsed: data.modelUsed ?? data.model_used ?? null,
        verificationStatus: data.executionRecord?.verification_status ?? null,
        searchUsed: data.executionRecord?.search_used ?? false,
      };

      setGuestConversations((prev) => {
        const existing = prev.get('guest');
        if (existing) {
          return new Map(prev).set('guest', {
            ...existing,
            messages: [...existing.messages, aiMessage],
            updatedAt: new Date(),
          });
        }
        return prev;
      });

      if (voiceSessionState !== 'IDLE' && voiceSessionState !== 'SESSION_ENDED') {
        voiceSession.speak(data.response);
      }

      console.log(
        `[ChatInterface] Guest request ${requestId} completed with ${conversationHistory.length} context messages`,
      );
    } catch (error) {
      // Intentional user cancellation is not an error — no error bubble.
      if (!timedOut && (error as { name?: string })?.name === 'AbortError') {
        console.log(`[ChatInterface] Guest request ${requestId} cancelled by user`);
        return;
      }
      console.error('[ChatInterface] Guest request failed:', error);

      // Determine error type and show appropriate message
      let errorMessage: string;

      if (timedOut || (error instanceof Error && error.name === 'AbortError')) {
        errorMessage = 'দুঃখিত, অনুরোধের সময়সীমা অতিক্রম করেছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
      } else if (error instanceof Error) {
        if (error.message === 'AI service unavailable') {
          errorMessage =
            'দুঃখিত, AI সার্ভিসটি বর্তমানে উপলব্ধ নেই। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'AI service timeout') {
          errorMessage =
            'দুঃখিত, AI সার্ভিসটি সময়সীমা অতিক্রম করেছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'Backend server error') {
          errorMessage = 'দুঃখিত, সার্ভারে একটি ত্রুটি হয়েছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'Authentication required') {
          errorMessage = 'দুঃখিত, আপনার সেশন মেয়াদ শেষ হয়েছে। অনুগ্রহ করে আবার লগ ইন করুন।';
        } else if (error.message === 'Request timeout') {
          errorMessage = 'দুঃখিত, অনুরোধ সময় শেষ হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
        } else if (error.message.includes('fetch') || error.message.includes('NetworkError')) {
          errorMessage =
            'দুঃখিত, সিস্টেম ব্যাকএন্ডের সাথে যোগাযোগ করতে সমস্যা হচ্ছে। অনুগ্রহ করে সার্ভিসটি চালু আছে কিনা পরীক্ষা করুন।';
        } else {
          errorMessage = 'দুঃখিত, একটি ত্রুটি হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
        }
      } else {
        errorMessage = 'দুঃখিত, একটি ত্রুটি হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
      }
      const errorObj: ConversationMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: errorMessage,
        timestamp: new Date(),
        isError: true,
      };
      setGuestConversations((prev) => {
        const existing = prev.get('guest');
        if (existing) {
          return new Map(prev).set('guest', {
            ...existing,
            messages: [...existing.messages, errorObj],
            updatedAt: new Date(),
          });
        }
        return prev;
      });
    } finally {
      clearTimeout(aiTimeoutId);
      setIsTyping(false);
      setActiveRequestId(null);
    }
  };

  /**
   * Send message to brain service (authenticated mode with persistence)
   */
  const handleSendMessage = async (userMessage: string, conversationId: string) => {
    // Prevent duplicate requests
    if (activeRequestId) {
      console.log('[ChatInterface] Request already active, ignoring duplicate submission');
      return;
    }

    // Generate unique request ID
    const requestId = `NEXUSAI_REQ_${Date.now()}_${Math.random().toString(36).substring(7)}`;
    setActiveRequestId(requestId);
    setIsTyping(true);
    console.log(`[ChatInterface] Starting request ${requestId} for conversation ${conversationId}`);

    // Abort previous request if exists
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    // Bounded request timeout — distinct from user-initiated cancellation.
    let timedOut = false;
    const aiTimeoutId = setTimeout(() => {
      timedOut = true;
      abortControllerRef.current?.abort();
    }, 60000);

    // Get conversation history for context (Phase 2)
    const conversationForRequest = conversations.get(conversationId);
    const conversationHistory = conversationForRequest
      ? conversationForRequest.messages.map((msg) => ({
          role: msg.role,
          content: msg.content,
          timestamp: msg.timestamp.toISOString(),
        }))
      : [];

    console.log(
      `[ChatInterface] Sending ${conversationHistory.length} messages in context for conversation ${conversationId}`,
    );

    try {
      // Persist user message first
      const userMsg: ConversationMessage = {
        id: crypto.randomUUID(),
        role: 'user',
        content: userMessage,
        timestamp: new Date(),
      };
      await addMessage(conversationId, userMsg);

      // Call backend AI service
      const response = await fetch('http://localhost:4000/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        credentials: 'include',
        signal: abortControllerRef.current.signal,
        body: JSON.stringify({
          message: userMessage,
          conversationId,
          context: conversationHistory,
          modelId: selectedModel !== 'auto' ? selectedModel : undefined, // Pass model selection for testing
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ error: 'Unknown error' }));

        // Distinguish between different error types
        if (response.status === 502) {
          throw new Error('AI service unavailable');
        } else if (response.status === 504) {
          throw new Error('AI service timeout');
        } else if (response.status === 500) {
          throw new Error('Backend server error');
        } else if (response.status === 401) {
          throw new Error('Authentication required');
        } else {
          throw new Error(errorData.error || 'AI service error');
        }
      }

      const data = await response.json();
      console.log(
        `[ChatInterface] Request ${requestId} completed successfully with ${conversationHistory.length} context messages`,
      );

      // Add assistant message to conversation
      const failureText = nativeFailureText(data, selectedModel !== 'auto' ? selectedModel : undefined);
      const aiMessage: ConversationMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: failureText ?? data.response,
        timestamp: new Date(),
        isError: failureText !== null,
        responseSource: data.responseSource ?? data.response_source ?? null,
        modelUsed: data.modelUsed ?? data.model_used ?? null,
        verificationStatus: data.executionRecord?.verification_status ?? null,
        searchUsed: data.executionRecord?.search_used ?? false,
      };

      if (failureText !== null) {
        // Failure is shown locally, never persisted as a conversation answer.
        setConversations((prev) => {
          const conv = prev.get(conversationId);
          if (!conv) return prev;
          return new Map(prev).set(conversationId, {
            ...conv,
            messages: [...conv.messages, aiMessage],
            updatedAt: new Date(),
          });
        });
      } else {
        await addMessage(conversationId, aiMessage);
      }
      if (voiceSessionState !== 'IDLE' && voiceSessionState !== 'SESSION_ENDED') {
        voiceSession.speak(aiMessage.content);
      }
    } catch (error) {
      // Intentional user cancellation is not an error — no error bubble.
      if (!timedOut && (error as { name?: string })?.name === 'AbortError') {
        console.log(`[ChatInterface] Request ${requestId} cancelled by user`);
        return;
      }
      console.log(`[ChatInterface] Request ${requestId} failed:`, error);

      // Determine error type and show appropriate message
      let errorMessage: string;

      if (timedOut || (error instanceof Error && error.name === 'AbortError')) {
        errorMessage = 'দুঃখিত, অনুরোধের সময়সীমা অতিক্রম করেছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
      } else if (error instanceof Error) {
        if (error.message === 'AI service unavailable') {
          errorMessage =
            'দুঃখিত, AI সার্ভিসটি বর্তমানে উপলব্ধ নেই। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'AI service timeout') {
          errorMessage =
            'দুঃখিত, AI সার্ভিসটি সময়সীমা অতিক্রম করেছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'Backend server error') {
          errorMessage = 'দুঃখিত, সার্ভারে একটি ত্রুটি হয়েছে। অনুগ্রহ করে পরে আবার চেষ্টা করুন।';
        } else if (error.message === 'Authentication required') {
          errorMessage = 'দুঃখিত, আপনার সেশন মেয়াদ শেষ হয়েছে। অনুগ্রহ করে আবার লগ ইন করুন।';
        } else if (error.message === 'Request timeout') {
          errorMessage = 'দুঃখিত, অনুরোধ সময় শেষ হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
        } else if (error.message.includes('fetch') || error.message.includes('NetworkError')) {
          errorMessage =
            'দুঃখিত, সিস্টেম ব্যাকএন্ডের সাথে যোগাযোগ করতে সমস্যা হচ্ছে। অনুগ্রহ করে সার্ভিসটি চালু আছে কিনা পরীক্ষা করুন।';
        } else {
          errorMessage = 'দুঃখিত, একটি ত্রুটি হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
        }
      } else {
        errorMessage = 'দুঃখিত, একটি ত্রুটি হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।';
      }

      // Show error message in UI (not persisted to database)
      const errorObj: ConversationMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: errorMessage,
        timestamp: new Date(),
        isError: true,
      };

      // Add error message only to local state (not database)
      setConversations((prev) => {
        const conv = prev.get(conversationId);
        if (!conv) return prev;

        const updated = {
          ...conv,
          messages: [...conv.messages, errorObj],
          updatedAt: new Date(),
        };

        return new Map(prev).set(conversationId, updated);
      });
    } finally {
      clearTimeout(aiTimeoutId);
      setIsTyping(false);
      setActiveRequestId(null);
      console.log(`[ChatInterface] Request ${requestId} cleanup complete`);
    }
  };

  /**
   * Submit an explicit message through the existing guest/auth pipelines.
   * Homepage submissions pass forceNewConversation so they never reuse an old chat.
   */
  submitMessage = useCallback(async (
    message: string,
    options: { forceNewConversation?: boolean } = {},
  ) => {
    if (submissionInFlightRef.current) {
      console.log('[ChatInterface] Submission already in flight, ignoring duplicate');
      return;
    }

    if (!message.trim()) return;

    submissionInFlightRef.current = true;
    setSubmissionError(null);
    setIsTyping(true);
    console.log(
      '[ChatInterface] Submitting message, authenticated:',
      isAuthenticated,
      'forceNewConversation:',
      options.forceNewConversation === true,
    );

    try {
      if (!isAuthenticated) {
        setInputValue('');
        await handleGuestMessage(message);
        return;
      }

      let convId = options.forceNewConversation ? null : activeConversationId;
      if (!convId) {
        try {
          console.log('[ChatInterface] Creating new conversation...');
          convId = await createConversation(message);
          console.log('[ChatInterface] Conversation created, ID:', convId);
        } catch (error) {
          console.error('[ChatInterface] Error creating conversation:', error);
          setSubmissionError(
            'দুঃখিত, কথোপকথন শুরু করতে সমস্যা হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।',
          );
          setInputValue((current) => (current.trim() ? current : message));
          return;
        }
      }

      if (!convId) {
        console.error('[ChatInterface] Failed to create conversation - conversation ID is null');
        setSubmissionError(
          'দুঃখিত, কথোপকথন শুরু করতে সমস্যা হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।',
        );
        setInputValue((current) => (current.trim() ? current : message));
        return;
      }

      setInputValue('');
      await handleSendMessage(message, convId);
    } catch (error) {
      console.error('[ChatInterface] Submission failed:', error);
      setSubmissionError(
        'দুঃখিত, একটি ত্রুটি হয়েছে। অনুগ্রহ করে আবার চেষ্টা করুন।',
      );
      setInputValue((current) => (current.trim() ? current : message));
    } finally {
      submissionInFlightRef.current = false;
      setIsTyping(false);
    }
  }, [isAuthenticated, activeConversationId, createConversation, handleGuestMessage, handleSendMessage]);

  /**
   * Cancel active request
   */
  const handleCancelRequest = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      console.log('[ChatInterface] Request cancelled by user');
    }
  };

  return (
    <div className="chat-container">
      {/* Model Selector (Test Mode) */}
      <div className="model-selector-bar" style={{ padding: '8px 16px', borderBottom: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', gap: '12px', fontSize: '13px' }}>
        <span style={{ color: 'var(--text-secondary)' }}>Model:</span>
        <select
          value={selectedModel}
          onChange={(e) => setSelectedModel(e.target.value)}
          style={{
            padding: '4px 8px',
            borderRadius: '4px',
            border: '1px solid var(--border-color)',
            background: 'var(--bg-secondary)',
            color: 'var(--text-primary)',
            fontSize: '13px'
          }}
        >
          <option value="auto">Auto (Default)</option>
          {availableModels.map(model => (
            <option key={model.id} value={model.id}>
              {model.name} ({model.params >= 1e6 ? `${(model.params / 1e6).toFixed(1)}M` : `${model.params}`})
            </option>
          ))}
        </select>
        {selectedModel !== 'auto' && (
          <span style={{ color: 'var(--accent-primary)', fontSize: '12px' }}>Test Mode</span>
        )}
      </div>

      {/* Voice Session Overlay */}
      <VoiceSessionOverlay
        state={voiceSessionState}
        errorMessage={voiceSessionError}
        onEndSession={() => {
          voiceSession.endSession();
          setVoiceSessionError('');
        }}
        onInterrupt={voiceSession.interrupt}
        onMicMute={voiceSession.setMicMuted}
        onSpeakerMute={voiceSession.setSpeakerMuted}
      />

      {/* Messages Area */}
      <div className="chat-messages">
        {!activeConversation && (
          <div className="chat-empty">
            <div className="empty-icon">
              <Zap size={48} />
            </div>
            <h2>Welcome to NexusAI</h2>
            <p>Your intelligent AI assistant</p>
            <p className="chat-empty-hint">
              {isAuthenticated
                ? 'Start a conversation below'
                : "Guest mode - chats won't be saved. Sign in to save your history."}
            </p>
          </div>
        )}

        {submissionError && (
          <div className="chat-message assistant error">
            <div className="message-avatar">
              <Zap size={20} style={{ color: 'var(--accent-primary)' }} />
            </div>
            <div className="message-content">
              <div className="message-text">{submissionError}</div>
            </div>
          </div>
        )}

        {activeConversation && activeConversation.messages.length === 0 && messagesLoading && (
          <div className="chat-messages-loading">
            <Skeleton className="h-6 w-48 mb-2" />
            <Skeleton className="h-4 w-32" />
          </div>
        )}

        {activeConversation && activeConversation.messages.length === 0 && !messagesLoading && (
          <div className="chat-messages-loading">No messages in this conversation yet.</div>
        )}

        {/* Show skeleton when conversationLoading is true but no messages yet */}
        {conversationLoading && activeConversation && activeConversation.messages.length === 0 && (
          <div className="chat-messages-loading">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="message-bubble">
                <Skeleton className="h-16 w-64 mb-2" />
                <Skeleton className="h-12 w-48" />
              </div>
            ))}
          </div>
        )}

        {activeConversation &&
          activeConversation.messages.map((message) => (
            <div
              key={message.id}
              className={`chat-message ${message.role === 'user' ? 'user' : 'assistant'} ${message.isError ? 'error' : ''}`}
            >
              <div className="message-avatar">
                {message.role === 'user' ? (
                  <div style={{ color: 'white', fontWeight: 600, fontSize: '14px' }}>U</div>
                ) : (
                  <Zap size={20} style={{ color: 'var(--accent-primary)' }} />
                )}
              </div>
              <div className="message-content">
                <div className="message-text">{message.content}</div>
                {message.role === 'assistant' && !message.isError && message.responseSource && (
                  <div className="message-provenance">
                    {provenanceLabel(message.responseSource, message.modelUsed, message.verificationStatus, message.searchUsed)}
                  </div>
                )}
              </div>
            </div>
          ))}

        {isTyping && (
          <div className="chat-message assistant">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <form onSubmit={handleSubmit}>
          <div className="chat-input-wrapper">
            <div className="chat-input-icon">
              <Zap size={20} />
            </div>
            <textarea
              className="chat-input"
              placeholder="Type your message to NexusData..."
              value={inputValue}
              onChange={handleInputChange}
              rows={1}
              onCompositionStart={() => {
                isComposing.current = true;
              }}
              onCompositionEnd={() => {
                isComposing.current = false;
              }}
              onKeyDown={(e) => {
                // Prevent submission during IME composition (Bengali/Banglish input)
                if (isComposing.current) return;
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSubmit(e);
                }
              }}
            />
            <OrbitButton
              isActive={voiceSessionState !== 'IDLE' && voiceSessionState !== 'SESSION_ENDED'}
              onStartSession={() => {
                voiceSession.startSession();
              }}
              onEndSession={() => {
                voiceSession.endSession();
              }}
            />
            <button
              type="submit"
              className="chat-send-button"
              disabled={!inputValue.trim() || isTyping}
              aria-label={isTyping ? 'Cancel request' : 'Send message'}
              title={isTyping ? 'Cancel request' : 'Send message'}
            >
              <Send size={20} />
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
