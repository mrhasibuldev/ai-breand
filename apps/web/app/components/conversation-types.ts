/**
 * Conversation Types
 *
 * Types for conversation management
 */

export interface ConversationMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  isError?: boolean;
  responseSource?: string | null;
  modelUsed?: string | null;
  verificationStatus?: string | null;
  searchUsed?: boolean;
}

export interface Conversation {
  id: string;
  title: string;
  messages: ConversationMessage[];
  createdAt: Date;
  updatedAt: Date;
  isPinned?: boolean;
  messageCount?: number;
  lastMessagePreview?: string | undefined;
}

export interface ConversationState {
  conversations: Map<string, Conversation>;
  activeConversationId: string | null;
}
