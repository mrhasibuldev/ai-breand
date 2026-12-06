'use client';

/**
 * NexusAI Premium Chat Interface
 * 
 * ChatGPT-inspired modern chat interface with:
 * - Premium dark/light themes
 * - Model selector with all 18 models
 * - Plus button for attachments
 * - File upload and processing
 * - Real-time streaming
 * - Mobile responsive design
 * - Full NexusAI Brain integration
 */

import { useState, useRef, useEffect, useMemo, useCallback } from 'react';
import { Send, Zap, Paperclip, X, FileText, Image as ImageIcon, Plus, ChevronDown, Check, AlertCircle, Loader2, Mic, Square } from 'lucide-react';
import { ConversationMessage, Conversation } from './conversation-types';
import { useAuth } from './AuthContext';
import { useConversationContext } from './ConversationContext';
import Skeleton from './Skeleton';
import { OrbitButton } from './OrbitButton';
import { VoiceSessionManager, type VoiceSessionState } from './VoiceSessionManager';
import { VoiceSessionOverlay } from './VoiceSessionOverlay';

// 18 NexusAI Models with full details
const NEXUSAI_MODELS = [
  { id: 'auto', name: 'Auto Mode', description: 'Automatic routing through Central Brain', status: 'OPERATIONAL', checkpoint: true, neural: true },
  { id: 'nexus-core-01-34m', name: 'Core-01-34M', description: 'General Intelligence (34.5M params)', status: 'UNDERTRAINED', checkpoint: true, neural: true },
  { id: 'nexus-core-01', name: 'Core-01', description: 'General Intelligence (8.8M params)', status: 'UNDERTRAINED', checkpoint: true, neural: true },
  { id: 'nexus-core-02', name: 'Core-02', description: 'Language & Conversational Intelligence', status: 'DISABLED', checkpoint: true, neural: false },
  { id: 'nexus-core-03', name: 'Core-03', description: 'Reasoning Intelligence (Math specialist)', status: 'MATH_SPECIALIST', checkpoint: true, neural: true },
  { id: 'nexus-core-04', name: 'Core-04', description: 'Knowledge Intelligence (33.4M params)', status: 'LANGUAGE_MISMATCH', checkpoint: true, neural: true },
  { id: 'nexus-medium', name: 'MediumTransformer', description: 'Emergency Fallback (2.5M params)', status: 'VERY_WEAK', checkpoint: true, neural: true },
  { id: 'nexusai-bn', name: 'Bengali Intelligence', description: 'Natural Bengali conversation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-en', name: 'English Intelligence', description: 'Natural English conversation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-code', name: 'Programming Intelligence', description: 'Code generation and debugging', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-math', name: 'Mathematical Intelligence', description: 'Math reasoning and calculation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-creative', name: 'Creative Intelligence', description: 'Creative thinking and brainstorming', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-interaction', name: 'Natural Interaction', description: 'Conversational tone adaptation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-decision', name: 'Decision Support', description: 'Decision analysis and recommendations', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-research', name: 'Research Intelligence', description: 'Scientific research and knowledge retrieval', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-vision', name: 'Visual Understanding', description: 'Image understanding and visual QA', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-image', name: 'Image Generation', description: 'Text-to-image generation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-video', name: 'Video Generation', description: 'Text-to-video generation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
  { id: 'nexusai-audio', name: 'Audio & Voice', description: 'Speech recognition and generation', status: 'ARCHITECTURE_READY', checkpoint: false, neural: false },
];

interface ChatInterfaceProps {
  initialMessage?: string | null;
}

export default function ChatInterface({ initialMessage }: ChatInterfaceProps = {}) {
  // State management
  const [inputValue, setInputValue] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [activeRequestId, setActiveRequestId] = useState<string | null>(null);
  const [submissionError, setSubmissionError] = useState<string | null>(null);
  const [selectedModel, setSelectedModel] = useState<string>('auto');
  const [isModelSelectorOpen, setIsModelSelectorOpen] = useState(false);
  const [isAttachmentMenuOpen, setIsAttachmentMenuOpen] = useState(false);
  const [attachedFiles, setAttachedFiles] = useState<File[]>([]);
  const [isFilePickerOpen, setIsFilePickerOpen] = useState(false);
  const [isComposing, setIsComposing] = useState(false);
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);
  const submissionInFlightRef = useRef(false);
  const pendingMessageProcessed = useRef(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const modelSelectorRef = useRef<HTMLDivElement>(null);
  const attachmentMenuRef = useRef<HTMLDivElement>(null);

  // Auth and conversation context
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

  // Guest conversations (in-memory)
  const [guestConversations, setGuestConversations] = useState<Map<string, Conversation>>(
    new Map(),
  );
  const [guestActiveConversationId, setGuestActiveConversationId] = useState<string | null>(null);

  // Voice session
  const [voiceSessionState, setVoiceSessionState] = useState<VoiceSessionState>('IDLE');
  const [voiceSessionError, setVoiceSessionError] = useState<string>('');

  const voiceSession = VoiceSessionManager({
    onStateChange: setVoiceSessionState,
    onError: (error) => setVoiceSessionError(error.message),
    onTranscript: (text) => {
      void submitMessage(text);
    },
  });

  // Get active conversation
  const activeConversation = useMemo(() => {
    if (isAuthenticated) {
      return getActiveConversation();
    }
    return guestActiveConversationId ? guestConversations.get(guestActiveConversationId) : null;
  }, [isAuthenticated, getActiveConversation, guestActiveConversationId, guestConversations]);

  // Auto-scroll to bottom
  useEffect(() => {
    if (activeConversation && activeConversation.messages.length > 0) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [activeConversation?.messages.length]);

  // Handle initial message
  useEffect(() => {
    if (!initialMessage?.trim() || pendingMessageProcessed.current) return;
    pendingMessageProcessed.current = true;
    setPendingMessage(null);
    void submitMessage(initialMessage, { forceNewConversation: true });
  }, [initialMessage]);

  // Close dropdowns when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (modelSelectorRef.current && !modelSelectorRef.current.contains(event.target as Node)) {
        setIsModelSelectorOpen(false);
      }
      if (attachmentMenuRef.current && !attachmentMenuRef.current.contains(event.target as Node)) {
        setIsAttachmentMenuOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Handle keyboard shortcuts
  const handleKeyDown = useCallback((e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey && !isComposing) {
      e.preventDefault();
      void submitMessage();
    }
  }, [isComposing]);

  // Submit message to API
  const submitMessage = useCallback(async (overrideMessage?: string, options?: { forceNewConversation?: boolean }) => {
    const message = overrideMessage || inputValue.trim();
    if (!message || submissionInFlightRef.current) return;

    submissionInFlightRef.current = true;
    setIsTyping(true);
    setSubmissionError(null);

    try {
      // Create conversation if needed
      let conversationId = activeConversationId;
      if (!conversationId || options?.forceNewConversation) {
        if (isAuthenticated) {
          const newConv = await createConversation('New Conversation');
          conversationId = newConv.id;
        } else {
          conversationId = 'guest';
          if (!guestConversations.has('guest')) {
            setGuestConversations(new Map([['guest', {
              id: 'guest',
              title: 'New Conversation',
              messages: [],
              createdAt: new Date(),
              updatedAt: new Date(),
            }]]));
          }
        }
      }

      // Add user message
      const userMessage: ConversationMessage = {
        id: crypto.randomUUID?.() || Date.now().toString(36) + Math.random().toString(36).substr(2),
        role: 'user',
        content: message,
        timestamp: new Date(),
      };

      if (isAuthenticated) {
        await addMessage(conversationId, userMessage);
      } else {
        setGuestConversations((prev) => {
          const existing = prev.get('guest');
          if (existing) {
            return new Map(prev).set('guest', {
              ...existing,
              messages: [...existing.messages, userMessage],
              updatedAt: new Date(),
            });
          }
          return prev;
        });
      }

      // Clear input
      setInputValue('');
      setAttachedFiles([]);

      // Send to API
      const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:4000';
      const response = await fetch(`${API_URL}/api/v1/ai/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json; charset=utf-8' },
        credentials: 'include',
        body: JSON.stringify({
          message,
          conversationId,
          modelId: selectedModel !== 'auto' ? selectedModel : undefined,
          attachments: attachedFiles.map(f => ({
            name: f.name,
            type: f.type,
            size: f.size,
          })),
        }),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      const data = await response.json();
      
      // Add AI response
      const aiMessage: ConversationMessage = {
        id: crypto.randomUUID?.() || Date.now().toString(36) + Math.random().toString(36).substr(2),
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
        responseSource: data.responseSource ?? data.response_source ?? null,
        modelUsed: data.modelUsed ?? data.model_used ?? null,
        verificationStatus: data.executionRecord?.verification_status ?? null,
        searchUsed: data.executionRecord?.search_used ?? false,
      };

      if (isAuthenticated) {
        await addMessage(conversationId, aiMessage);
      } else {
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
      }

      // Voice response
      if (voiceSessionState !== 'IDLE' && voiceSessionState !== 'SESSION_ENDED') {
        voiceSession.speak(data.response);
      }

    } catch (error) {
      console.error('[ChatInterface] Request failed:', error);
      setSubmissionError(error instanceof Error ? error.message : 'Request failed');
    } finally {
      setIsTyping(false);
      submissionInFlightRef.current = false;
    }
  }, [inputValue, activeConversationId, isAuthenticated, selectedModel, attachedFiles, voiceSessionState]);

  // File upload handlers
  const handleFileSelect = useCallback((files: FileList | null) => {
    if (!files) return;
    const newFiles = Array.from(files);
    setAttachedFiles(prev => [...prev, ...newFiles]);
    setIsFilePickerOpen(false);
    setIsAttachmentMenuOpen(false);
  }, []);

  const removeFile = useCallback((index: number) => {
    setAttachedFiles(prev => prev.filter((_, i) => i !== index));
  }, []);

  // Get selected model info
  const selectedModelInfo = NEXUSAI_MODELS.find(m => m.id === selectedModel) || NEXUSAI_MODELS[0];

  return (
    <div className="flex flex-col h-full bg-gray-50 dark:bg-gray-900">
      {/* Header with Model Selector */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800">
        <div className="flex items-center space-x-2">
          <Zap className="w-5 h-5 text-blue-600" />
          <span className="font-semibold text-gray-900 dark:text-white">NexusAI</span>
        </div>
        
        {/* Model Selector */}
        <div className="relative" ref={modelSelectorRef}>
          <button
            onClick={() => setIsModelSelectorOpen(!isModelSelectorOpen)}
            className="flex items-center space-x-2 px-3 py-1.5 rounded-lg border border-gray-300 dark:border-gray-600 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
          >
            <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
              {selectedModelInfo.name}
            </span>
            <ChevronDown className="w-4 h-4 text-gray-500" />
          </button>

          {/* Model Dropdown */}
          {isModelSelectorOpen && (
            <div className="absolute right-0 mt-2 w-80 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 z-50 max-h-96 overflow-y-auto">
              <div className="p-2">
                <div className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide px-2 py-1">
                  Select Model
                </div>
                {NEXUSAI_MODELS.map((model) => (
                  <button
                    key={model.id}
                    onClick={() => {
                      setSelectedModel(model.id);
                      setIsModelSelectorOpen(false);
                    }}
                    className={`w-full text-left px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors ${
                      selectedModel === model.id ? 'bg-blue-50 dark:bg-blue-900/20' : ''
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <span className="font-medium text-sm text-gray-900 dark:text-white">
                            {model.name}
                          </span>
                          {selectedModel === model.id && (
                            <Check className="w-4 h-4 text-blue-600" />
                          )}
                        </div>
                        <div className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                          {model.description}
                        </div>
                        <div className="flex items-center space-x-2 mt-1">
                          <span className={`text-xs px-1.5 py-0.5 rounded ${
                            model.status === 'OPERATIONAL' ? 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400' :
                            model.status === 'DISABLED' ? 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400' :
                            'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400'
                          }`}>
                            {model.status}
                          </span>
                          {model.checkpoint && (
                            <span className="text-xs text-gray-500">✓ Checkpoint</span>
                          )}
                          {model.neural && (
                            <span className="text-xs text-gray-500">✓ Neural</span>
                          )}
                        </div>
                      </div>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4">
        {activeConversation?.messages.length === 0 && !isTyping && (
          <div className="flex flex-col items-center justify-center h-full text-center">
            <Zap className="w-12 h-12 text-blue-600 mb-4" />
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
              Welcome to NexusAI
            </h2>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              Your independent AI ecosystem with 18 specialized models
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-500">
              Select a model and start chatting
            </p>
          </div>
        )}

        {activeConversation?.messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                message.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white dark:bg-gray-800 text-gray-900 dark:text-white border border-gray-200 dark:border-gray-700'
              }`}
            >
              <div className="prose prose-sm dark:prose-invert max-w-none">
                {message.content}
              </div>
              {message.modelUsed && (
                <div className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                  Model: {message.modelUsed}
                </div>
              )}
            </div>
          </div>
        ))}

        {isTyping && (
          <div className="flex justify-start">
            <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl px-4 py-3">
              <div className="flex items-center space-x-2">
                <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
                <span className="text-sm text-gray-600 dark:text-gray-400">Thinking...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Error Message */}
      {submissionError && (
        <div className="mx-4 mb-2 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
          <div className="flex items-center space-x-2">
            <AlertCircle className="w-4 h-4 text-red-600" />
            <span className="text-sm text-red-800 dark:text-red-400">{submissionError}</span>
          </div>
        </div>
      )}

      {/* Input Area */}
      <div className="border-t border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800 p-4">
        {/* Attachment Previews */}
        {attachedFiles.length > 0 && (
          <div className="mb-3 flex flex-wrap gap-2">
            {attachedFiles.map((file, index) => (
              <div
                key={index}
                className="flex items-center space-x-2 bg-gray-100 dark:bg-gray-700 rounded-lg px-3 py-1.5"
              >
                {file.type.startsWith('image/') ? (
                  <ImageIcon className="w-4 h-4 text-gray-500" />
                ) : (
                  <FileText className="w-4 h-4 text-gray-500" />
                )}
                <span className="text-sm text-gray-700 dark:text-gray-300 truncate max-w-[120px]">
                  {file.name}
                </span>
                <button
                  onClick={() => removeFile(index)}
                  className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}

        <div className="flex items-end space-x-2">
          {/* Plus Button */}
          <div className="relative" ref={attachmentMenuRef}>
            <button
              onClick={() => setIsAttachmentMenuOpen(!isAttachmentMenuOpen)}
              className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
              aria-label="Attach files"
              title="Attach files"
            >
              <Plus className="w-5 h-5 text-gray-600 dark:text-gray-400" />
            </button>

            {/* Attachment Menu */}
            {isAttachmentMenuOpen && (
              <div className="absolute bottom-full left-0 mb-2 w-48 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 z-50">
                <div className="p-2">
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors flex items-center space-x-2"
                    aria-label="Upload file"
                  >
                    <Paperclip className="w-4 h-4" />
                    <span className="text-sm">Upload File</span>
                  </button>
                  <button
                    onClick={() => {
                      fileInputRef.current?.setAttribute('accept', 'image/*');
                      fileInputRef.current?.click();
                    }}
                    className="w-full text-left px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors flex items-center space-x-2"
                    aria-label="Upload image"
                  >
                    <ImageIcon className="w-4 h-4" />
                    <span className="text-sm">Upload Image</span>
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Hidden file input */}
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept=".pdf,.txt,.docx,.csv,.xlsx,.json,.jpg,.jpeg,.png,.gif,.webp"
            onChange={(e) => handleFileSelect(e.target.files)}
            className="hidden"
          />

          {/* Text Input */}
          <div className="flex-1 relative">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              onCompositionStart={() => setIsComposing(true)}
              onCompositionEnd={() => setIsComposing(false)}
              placeholder="Message NexusAI..."
              className="w-full resize-none rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 px-4 py-3 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows={1}
              style={{ minHeight: '44px', maxHeight: '120px' }}
            />
          </div>

          {/* Voice Button */}
          <button
            onClick={voiceSession.toggleVoiceSession}
            className={`p-2 rounded-lg transition-colors ${
              voiceSessionState !== 'IDLE' 
                ? 'bg-red-100 text-red-600 dark:bg-red-900/30 dark:text-red-400' 
                : 'hover:bg-gray-100 dark:hover:bg-gray-700'
            }`}
          >
            {voiceSessionState !== 'IDLE' ? (
              <Square className="w-5 h-5" />
            ) : (
              <Mic className="w-5 h-5 text-gray-600 dark:text-gray-400" />
            )}
          </button>

          {/* Send Button */}
          <button
            onClick={() => void submitMessage()}
            disabled={!inputValue.trim() || isTyping}
            className={`p-2 rounded-lg transition-colors ${
              inputValue.trim() && !isTyping
                ? 'bg-blue-600 text-white hover:bg-blue-700'
                : 'bg-gray-200 text-gray-400 dark:bg-gray-700 dark:text-gray-500 cursor-not-allowed'
            }`}
            aria-label="Send message"
            title="Send message"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>

      {/* Voice Session Overlay */}
      <VoiceSessionOverlay
        state={voiceSessionState}
        error={voiceSessionError}
        onClose={voiceSession.endSession}
      />
    </div>
  );
}
