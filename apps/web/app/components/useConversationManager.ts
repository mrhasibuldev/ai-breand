/**
 * Conversation Manager Hook
 *
 * Manages conversation state with backend API persistence
 * React state is used for UI rendering, backend API is source of truth
 */

import { useState, useCallback, useEffect, useRef } from 'react';
import { Conversation, ConversationMessage } from './conversation-types';
import { useAuth } from './AuthContext';
import * as backendConversationService from '../../lib/backend-conversation';

export type ConversationManager = ReturnType<typeof useConversationManager>;

export function useConversationManager() {
  const [conversations, setConversations] = useState<Map<string, Conversation>>(new Map());
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [messagesLoading, setMessagesLoading] = useState(false);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [pendingMessage, setPendingMessage] = useState<string | null>(null);
  const conversationEpochRef = useRef(0);
  const { isAuthenticated, initialized, loading: authLoading } = useAuth();

  // Local storage key for last active conversation
  const LAST_ACTIVE_CONV_KEY = 'nexusai_last_active_conversation';

  /**
   * Load messages for a specific conversation
   */
  const loadMessagesForConversation = useCallback(
    async (conversationId: string) => {
      if (!isAuthenticated) {
        console.log('[ConversationManager] Not authenticated, skipping message load');
        return;
      }

      setMessagesLoading(true);
      try {
        const conversationData = await backendConversationService.getConversation(conversationId);

        if (!conversationData) {
          console.warn('[ConversationManager] Conversation not found:', conversationId);
          return;
        }

        // Convert backend messages to local format
        const messages: ConversationMessage[] = conversationData.messages.map((msg) => ({
          id: msg.id,
          role: msg.sender_role,
          content: msg.content,
          timestamp: new Date(msg.created_at),
        }));

        setConversations((prev) => {
          const conv = prev.get(conversationId);
          if (!conv) return prev;

          const updated = {
            ...conv,
            messages,
          };

          return new Map(prev).set(conversationId, updated);
        });

        console.log('[ConversationManager] Loaded messages:', messages.length);
      } catch (error) {
        console.error('[ConversationManager] Failed to load messages:', error);
      } finally {
        setMessagesLoading(false);
      }
    },
    [isAuthenticated],
  );

  /**
   * Load conversations from backend
   */
  const loadConversationsFromBackend = useCallback(async () => {
    if (!isAuthenticated) {
      console.log('[ConversationManager] Not authenticated, skipping load');
      return;
    }

    setLoading(true);
    setLoadError(null);
    const epoch = conversationEpochRef.current;
    try {
      const backendConversations = await backendConversationService.listConversations();

      // Convert backend conversations to local format
      const convMap = new Map<string, Conversation>();
      for (const conv of backendConversations) {
        const lastActivity = conv.last_activity_at || conv.ended_at || conv.started_at;
        convMap.set(conv.id, {
          id: conv.id,
          title: conv.title,
          messages: [], // Messages loaded separately
          createdAt: new Date(conv.started_at),
          updatedAt: new Date(lastActivity),
          isPinned: conv.is_pinned ?? false,
          messageCount: conv.message_count ?? 0,
          lastMessagePreview: conv.last_message_preview ?? undefined,
        });
      }

      setConversations(convMap);
      console.log('[ConversationManager] Loaded conversations from backend:', convMap.size);

      if (conversationEpochRef.current !== epoch) {
        console.log('[ConversationManager] Skipping stale active conversation restore');
        return;
      }

      // Restore last active conversation from localStorage
      try {
        const lastActiveId = localStorage.getItem(LAST_ACTIVE_CONV_KEY);
        if (lastActiveId && convMap.has(lastActiveId)) {
          conversationEpochRef.current += 1;
          setActiveConversationId(lastActiveId);
          console.log('[ConversationManager] Restored last active conversation:', lastActiveId);
          // Load persisted messages — without this the chat opens empty
          loadMessagesForConversation(lastActiveId);
        }
      } catch (e) {
        console.warn('[ConversationManager] Failed to restore last active conversation:', e);
      }
    } catch (error) {
      // Don't log expected 401/403 errors for unauthenticated state
      if (error instanceof Error && !error.message.includes('Unauthorized') && !error.message.includes('401') && !error.message.includes('403')) {
        console.error('[ConversationManager] Failed to load conversations:', error);
        setLoadError('Failed to load conversations. Please try again.');
      }
      // Don't throw - let the app continue even if conversation load fails
    } finally {
      setLoading(false);
    }
  }, [isAuthenticated, loadMessagesForConversation]);

  /**
   * Load conversations on mount when authenticated
   */
  useEffect(() => {
    if (isAuthenticated) {
      loadConversationsFromBackend();
    } else if (initialized && !authLoading) {
      // Clear conversations only after auth initialization confirms logged-out state.
      conversationEpochRef.current += 1;
      setConversations(new Map());
      setActiveConversationId(null);
      localStorage.removeItem(LAST_ACTIVE_CONV_KEY);
    }
  }, [isAuthenticated, initialized, authLoading, loadConversationsFromBackend]);

  /**
   * Save last active conversation to localStorage
   */
  useEffect(() => {
    if (activeConversationId) {
      localStorage.setItem(LAST_ACTIVE_CONV_KEY, activeConversationId);
    }
  }, [activeConversationId]);

  /**
   * Create a new conversation in backend
   */
  const createConversation = useCallback(
    async (initialMessage?: string): Promise<string | null> => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot create conversation: not authenticated');
        throw new Error('Not authenticated');
      }

      const title = initialMessage
        ? initialMessage.substring(0, 30) + (initialMessage.length > 30 ? '...' : '')
        : 'New Conversation';

      try {
        const backendConv = await backendConversationService.createConversation({ title });

        // Add to local state
        const newConversation: Conversation = {
          id: backendConv.id,
          title: backendConv.title,
          messages: [],
          createdAt: new Date(backendConv.started_at),
          updatedAt: new Date(backendConv.started_at),
        };

        conversationEpochRef.current += 1;
        setConversations((prev) => new Map(prev).set(backendConv.id, newConversation));
        setActiveConversationId(backendConv.id);

        return backendConv.id;
      } catch (error) {
        console.error('[ConversationManager] Error creating conversation:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Select a conversation and load its messages
   */
  const selectConversation = useCallback(
    async (id: string) => {
      conversationEpochRef.current += 1;
      setActiveConversationId(id);
      await loadMessagesForConversation(id);
    },
    [loadMessagesForConversation],
  );

  /**
   * Delete a conversation
   */
  const deleteConversation = useCallback(
    async (id: string) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot delete conversation: not authenticated');
        return;
      }

      const success = await backendConversationService.deleteConversation(id);

      if (success) {
        setConversations((prev) => {
          const newMap = new Map(prev);
          newMap.delete(id);
          return newMap;
        });

        if (activeConversationId === id) {
          conversationEpochRef.current += 1;
          setActiveConversationId(null);
        }
      }
    },
    [activeConversationId, isAuthenticated],
  );

  /**
   * Add a message to a conversation (persist to backend)
   */
  const addMessage = useCallback(
    async (conversationId: string, message: ConversationMessage) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot add message: not authenticated');
        throw new Error('Not authenticated');
      }

      // Add to local state first for immediate UI feedback
      setConversations((prev) => {
        const conv = prev.get(conversationId);
        if (!conv) return prev;

        const updated = {
          ...conv,
          messages: [...conv.messages, message],
          updatedAt: new Date(),
          messageCount: (conv.messageCount ?? conv.messages.length) + 1,
          lastMessagePreview: message.content.slice(0, 140),
        };

        return new Map(prev).set(conversationId, updated);
      });

      // Persist to backend
      try {
        const backendMessage = await backendConversationService.createMessage(conversationId, {
          senderRole: message.role,
          content: message.content,
        });

        console.log('[ConversationManager] Message persisted to backend:', backendMessage.id);
      } catch (error) {
        console.error(
          '[ConversationManager] Error adding message, rolling back optimistic update:',
          error,
        );
        // Roll back optimistic update - remove the message from local state
        setConversations((prev) => {
          const conv = prev.get(conversationId);
          if (!conv) return prev;

          const messagesWithoutFailed = conv.messages.filter((msg) => msg.id !== message.id);
          const lastMessage =
            messagesWithoutFailed.length > 0
              ? messagesWithoutFailed[messagesWithoutFailed.length - 1]
              : undefined;
          const updated = {
            ...conv,
            messages: messagesWithoutFailed,
            updatedAt: new Date(),
            messageCount: Math.max(0, (conv.messageCount ?? conv.messages.length) - 1),
            lastMessagePreview: lastMessage?.content.slice(0, 140),
          };

          return new Map(prev).set(conversationId, updated);
        });
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Start a fresh chat without creating a backend conversation.
   * The conversation is persisted lazily on the first message send.
   */
  const startNewChat = useCallback(() => {
    conversationEpochRef.current += 1;
    setActiveConversationId(null);
    localStorage.removeItem(LAST_ACTIVE_CONV_KEY);
  }, []);

  /**
   * Set pin status for a conversation
   */
  const setPinStatus = useCallback(
    async (conversationId: string, isPinned: boolean) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot set pin status: not authenticated');
        throw new Error('Not authenticated');
      }

      try {
        await backendConversationService.setPinStatus(conversationId, isPinned);

        // Update local state
        setConversations((prev) => {
          const conv = prev.get(conversationId);
          if (!conv) return prev;

          const updated = { ...conv, isPinned };
          return new Map(prev).set(conversationId, updated);
        });

        console.log('[ConversationManager] Pin status updated:', conversationId, isPinned);
      } catch (error) {
        console.error('[ConversationManager] Failed to set pin status:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Update conversation title
   */
  const updateConversationTitle = useCallback(
    async (conversationId: string, title: string) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot update title: not authenticated');
        throw new Error('Not authenticated');
      }

      try {
        await backendConversationService.updateConversationTitle(conversationId, title);

        // Update local state
        setConversations((prev) => {
          const conv = prev.get(conversationId);
          if (!conv) return prev;

          const updated = { ...conv, title };
          return new Map(prev).set(conversationId, updated);
        });

        console.log('[ConversationManager] Title updated:', conversationId, title);
      } catch (error) {
        console.error('[ConversationManager] Failed to update title:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Create share token for a conversation
   */
  const createShareToken = useCallback(
    async (conversationId: string, expiresInHours?: number, maxAccess?: number) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot create share token: not authenticated');
        throw new Error('Not authenticated');
      }

      try {
        const result = await backendConversationService.createShareToken(
          conversationId,
          expiresInHours,
          maxAccess,
        );
        console.log('[ConversationManager] Share token created:', result.id);
        return result;
      } catch (error) {
        console.error('[ConversationManager] Failed to create share token:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * List share tokens for a conversation
   */
  const listShareTokens = useCallback(
    async (conversationId: string) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot list share tokens: not authenticated');
        throw new Error('Not authenticated');
      }

      try {
        const tokens = await backendConversationService.listShareTokens(conversationId);
        return tokens;
      } catch (error) {
        console.error('[ConversationManager] Failed to list share tokens:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Revoke a share token
   */
  const revokeShareToken = useCallback(
    async (conversationId: string, tokenId: string) => {
      if (!isAuthenticated) {
        console.error('[ConversationManager] Cannot revoke share token: not authenticated');
        throw new Error('Not authenticated');
      }

      try {
        await backendConversationService.revokeShareToken(conversationId, tokenId);
        console.log('[ConversationManager] Share token revoked:', tokenId);
      } catch (error) {
        console.error('[ConversationManager] Failed to revoke share token:', error);
        throw error;
      }
    },
    [isAuthenticated],
  );

  /**
   * Get active conversation
   */
  const getActiveConversation = useCallback((): Conversation | null => {
    if (!activeConversationId) return null;
    return conversations.get(activeConversationId) || null;
  }, [activeConversationId, conversations]);

  /**
   * Get all conversations as array
   */
  const getConversationsArray = useCallback((): Conversation[] => {
    return Array.from(conversations.values()).sort(
      (a, b) => b.updatedAt.getTime() - a.updatedAt.getTime(),
    );
  }, [conversations]);

  return {
    conversations,
    activeConversationId,
    loading,
    createConversation,
    selectConversation,
    deleteConversation,
    addMessage,
    getActiveConversation,
    getConversationsArray,
    loadConversationsFromBackend,
    loadError,
    messagesLoading,
    startNewChat,
    setConversations,
    setPinStatus,
    updateConversationTitle,
    createShareToken,
    listShareTokens,
    revokeShareToken,
    pendingMessage,
    setPendingMessage,
  };
}
