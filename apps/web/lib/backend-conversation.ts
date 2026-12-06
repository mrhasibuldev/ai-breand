/**
 * Backend Conversation Service
 *
 * Handles conversation operations using the backend API
 */

const API_BASE = process.env.NEXT_PUBLIC_API_ORIGIN || 'http://localhost:4000';
const REQUEST_TIMEOUT = 30000; // 30 seconds (Neon cloud DB round-trip can be slower than local)

export interface Conversation {
  id: string;
  account_id: string;
  title: string;
  status: 'active' | 'ended' | 'deleted';
  started_at: string;
  ended_at: string | null;
  deleted_at: string | null;
  is_pinned?: boolean;
  message_count?: number;
  last_message_preview?: string | null;
  last_activity_at?: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  sender_role: 'user' | 'assistant' | 'system';
  content: string;
  created_at: string;
}

export interface CreateConversationInput {
  title?: string;
}

export interface CreateMessageInput {
  senderRole: 'user' | 'assistant' | 'system';
  content: string;
}

/**
 * Fetch with timeout
 */
async function fetchWithTimeout(
  url: string,
  options: RequestInit = {},
  timeout = REQUEST_TIMEOUT,
): Promise<Response> {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeout);
  const startTime = Date.now();

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);
    return response;
  } catch (error) {
    clearTimeout(timeoutId);
    const elapsed = Date.now() - startTime;
    if (error instanceof Error && error.name === 'AbortError') {
      console.error(`[backend-conversation] Request timed out after ${elapsed}ms: ${url}`);
      throw new Error(`Request timeout after ${elapsed}ms`);
    }
    // Don't log network errors for expected 401s (unauthenticated state)
    if (!(error instanceof Error && error.message.includes('NetworkError'))) {
      console.error(`[backend-conversation] Request failed after ${elapsed}ms: ${url}`, error);
    }
    throw error;
  }
}

/**
 * List user's conversations
 */
export async function listConversations(): Promise<Conversation[]> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations`, {
    method: 'GET',
    credentials: 'include',
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to list conversations';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Get specific conversation with messages
 */
export async function getConversation(
  id: string,
): Promise<{ conversation: Conversation; messages: Message[] } | null> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations/${id}`, {
    method: 'GET',
    credentials: 'include',
  });

  if (response.status === 404) {
    return null; // Conversation not found
  }

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to get conversation';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Create a new conversation
 */
export async function createConversation(input: CreateConversationInput): Promise<Conversation> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to create conversation';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Add message to conversation
 */
export async function createMessage(
  conversationId: string,
  input: CreateMessageInput,
): Promise<Message> {
  const response = await fetchWithTimeout(
    `${API_BASE}/api/v1/conversations/${conversationId}/messages`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify(input),
    },
  );

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to create message';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Delete conversation
 */
export async function deleteConversation(id: string): Promise<boolean> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations/${id}`, {
    method: 'DELETE',
    credentials: 'include',
  });

  if (response.status === 404) {
    return false; // Conversation not found
  }

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to delete conversation';
    throw new Error(errorMessage);
  }

  return response.status === 204;
}

/**
 * Set pin status for a conversation
 */
export async function setPinStatus(id: string, isPinned: boolean): Promise<Conversation> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations/${id}/pin`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({ is_pinned: isPinned }),
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to update pin status';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * List pinned conversations
 */
export async function listPinnedConversations(): Promise<Conversation[]> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations/pinned`, {
    method: 'GET',
    credentials: 'include',
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to list pinned conversations';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Update conversation title
 */
export async function updateConversationTitle(id: string, title: string): Promise<Conversation> {
  const response = await fetchWithTimeout(`${API_BASE}/api/v1/conversations/${id}`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
    },
    credentials: 'include',
    body: JSON.stringify({ title }),
  });

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to update conversation title';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Create share token for a conversation
 */
export async function createShareToken(
  conversationId: string,
  expiresInHours?: number,
  maxAccess?: number,
): Promise<{ id: string; share_url: string; expires_at?: string; max_access?: number }> {
  const response = await fetchWithTimeout(
    `${API_BASE}/api/v1/conversations/${conversationId}/share-tokens`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      credentials: 'include',
      body: JSON.stringify({ expires_in_hours: expiresInHours, max_access: maxAccess }),
    },
  );

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to create share token';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * List share tokens for a conversation
 */
export async function listShareTokens(
  conversationId: string,
): Promise<
  Array<{
    id: string;
    created_at: string;
    expires_at?: string;
    access_count: number;
    max_access?: number;
    revoked_at?: string;
  }>
> {
  const response = await fetchWithTimeout(
    `${API_BASE}/api/v1/conversations/${conversationId}/share-tokens`,
    {
      method: 'GET',
      credentials: 'include',
    },
  );

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to list share tokens';
    throw new Error(errorMessage);
  }

  return response.json();
}

/**
 * Revoke a share token
 */
export async function revokeShareToken(conversationId: string, tokenId: string): Promise<void> {
  const response = await fetchWithTimeout(
    `${API_BASE}/api/v1/conversations/${conversationId}/share-tokens/${tokenId}`,
    {
      method: 'DELETE',
      credentials: 'include',
    },
  );

  if (!response.ok) {
    const error = await response.json();
    const errorMessage = typeof error === 'object' && error.message ? error.message : error.error || 'Failed to revoke share token';
    throw new Error(errorMessage);
  }
}
