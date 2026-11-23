/**
 * Conversation Context
 *
 * Provides shared conversation state across the application
 * to avoid multiple independent useConversationManager instances
 */

import { createContext, useContext, ReactNode } from 'react';
import type { ConversationManager } from './useConversationManager';

const ConversationContext = createContext<ConversationManager | null>(null);

export function ConversationProvider({
  children,
  conversationManager,
}: {
  children: ReactNode;
  conversationManager: ConversationManager;
}) {
  return (
    <ConversationContext.Provider value={conversationManager}>
      {children}
    </ConversationContext.Provider>
  );
}

export function useConversationContext(): ConversationManager {
  const context = useContext(ConversationContext);
  if (!context) {
    throw new Error('useConversationContext must be used within ConversationProvider');
  }
  return context;
}
