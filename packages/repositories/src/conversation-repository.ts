/**
 * Conversation Repository
 *
 * Handles conversation persistence with ownership validation
 */

import type { DatabaseClient } from '@nexusai/database-core';

export interface Conversation {
  readonly id: string;
  readonly accountId: string;
  readonly status: 'active' | 'ended' | 'deleted';
  readonly title?: string;
  readonly startedAt: string;
  readonly endedAt?: string;
  readonly deletedAt?: string;
  readonly isPinned: boolean;
}

export interface ShareToken {
  readonly id: string;
  readonly conversationId: string;
  readonly accountId: string;
  readonly tokenHash: string;
  readonly createdAt: string;
  readonly expiresAt?: string | null;
  readonly accessCount: number;
  readonly maxAccess?: number | null;
  readonly revokedAt?: string | null;
}

export interface CreateShareTokenInput {
  readonly conversationId: string;
  readonly accountId: string;
  readonly tokenHash: string;
  readonly expiresAt?: string;
  readonly maxAccess?: number;
}

export interface CreateConversationInput {
  readonly accountId: string;
  readonly title?: string;
}

export interface ConversationListItem extends Conversation {
  readonly messageCount: number;
  readonly lastMessagePreview?: string;
  readonly lastActivityAt: string;
  readonly isPinned: boolean;
}

interface ConversationListRow {
  id: string;
  account_id: string;
  status: string;
  title?: string;
  started_at: string;
  ended_at?: string;
  deleted_at?: string;
  is_pinned?: boolean;
  message_count: string | number;
  last_message_preview?: string;
  last_activity_at?: string;
}

interface ConversationRow {
  id: string;
  account_id: string;
  status: string;
  title?: string;
  started_at: string;
  ended_at?: string;
  deleted_at?: string;
  is_pinned?: boolean;
}

interface ShareTokenRow {
  id: string;
  conversation_id: string;
  account_id: string;
  token_hash: string;
  created_at: string;
  expires_at?: string;
  access_count: number;
  max_access?: number;
  revoked_at?: string;
}

export class ConversationRepository {
  constructor(private readonly db: DatabaseClient) {}

  /**
   * Find conversation by ID with ownership check
   */
  async findById(accountId: string, id: string): Promise<Conversation | null> {
    const result = await this.db.query<ConversationRow>(
      `SELECT id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned
       FROM nexus.conversations
       WHERE id = $1 AND account_id = $2 AND deleted_at IS NULL`,
      [id, accountId],
    );

    const row = result.rows[0];
    if (!row) return null;

    // Explicitly map snake_case to camelCase to match Conversation interface
    return {
      id: row.id,
      accountId: row.account_id,
      status: row.status as 'active' | 'ended' | 'deleted',
      title: row.title,
      startedAt: row.started_at,
      endedAt: row.ended_at,
      deletedAt: row.deleted_at,
      isPinned: row.is_pinned ?? false,
    };
  }

  /**
   * List all conversations for an account
   */
  async listByAccountId(accountId: string): Promise<readonly Conversation[]> {
    const result = await this.db.query<ConversationRow>(
      `SELECT id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned
       FROM nexus.conversations
       WHERE account_id = $1 AND deleted_at IS NULL
       ORDER BY started_at DESC`,
      [accountId],
    );

    return result.rows.map((row) => ({
      id: row.id,
      accountId: row.account_id,
      status: row.status as 'active' | 'ended' | 'deleted',
      title: row.title,
      startedAt: row.started_at,
      endedAt: row.ended_at,
      deletedAt: row.deleted_at,
      isPinned: row.is_pinned ?? false,
    }));
  }

  /**
   * List conversations with message stats — single query, no N+1.
   * last_activity_at = latest message created_at, falling back to started_at.
   */
  async listWithStats(accountId: string): Promise<readonly ConversationListItem[]> {
    const result = await this.db.query<ConversationListRow>(
      `SELECT c.id, c.account_id, c.status, c.title, c.started_at, c.ended_at, c.deleted_at, c.is_pinned,
              COALESCE(s.cnt, 0) AS message_count,
              lp.content AS last_message_preview,
              COALESCE(s.last_at, c.started_at) AS last_activity_at
       FROM nexus.conversations c
       LEFT JOIN LATERAL (
         SELECT COUNT(*) AS cnt, MAX(created_at) AS last_at
         FROM nexus.messages
         WHERE conversation_id = c.id AND deleted_at IS NULL
       ) s ON true
       LEFT JOIN LATERAL (
         SELECT content FROM nexus.messages
         WHERE conversation_id = c.id AND deleted_at IS NULL
         ORDER BY sequence_no DESC LIMIT 1
       ) lp ON true
       WHERE c.account_id = $1 AND c.deleted_at IS NULL
       ORDER BY last_activity_at DESC, c.started_at DESC`,
      [accountId],
    );

    return result.rows.map((r) => ({
      id: r.id,
      accountId: r.account_id,
      status: r.status as 'active' | 'ended' | 'deleted',
      title: r.title,
      startedAt: r.started_at,
      endedAt: r.ended_at,
      deletedAt: r.deleted_at,
      isPinned: r.is_pinned ?? false,
      messageCount: Number(r.message_count) || 0,
      lastMessagePreview: r.last_message_preview ?? undefined,
      lastActivityAt: r.last_activity_at ?? r.started_at,
    }));
  }

  /**
   * Create a new conversation
   */
  async create(input: CreateConversationInput): Promise<Conversation> {
    const result = await this.db.query<ConversationRow>(
      `INSERT INTO nexus.conversations (account_id, title, status)
       VALUES ($1, $2, 'active')
       RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned`,
      [input.accountId, input.title || null],
    );

    const row = result.rows[0];
    return {
      id: row.id,
      accountId: row.account_id,
      status: row.status as 'active' | 'ended' | 'deleted',
      title: row.title,
      startedAt: row.started_at,
      endedAt: row.ended_at,
      deletedAt: row.deleted_at,
      isPinned: row.is_pinned ?? false,
    };
  }

  /**
   * Update conversation title
   */
  async updateTitle(accountId: string, id: string, title: string): Promise<Conversation | null> {
    const result = await this.db.query<ConversationRow>(
      `UPDATE nexus.conversations
       SET title = $1
       WHERE id = $2 AND account_id = $3 AND deleted_at IS NULL
       RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned`,
      [title, id, accountId],
    );

    const row = result.rows[0];
    if (!row) return null;

    // Explicitly map snake_case to camelCase to match Conversation interface
    return {
      id: row.id,
      accountId: row.account_id,
      status: row.status as 'active' | 'ended' | 'deleted',
      title: row.title,
      startedAt: row.started_at,
      endedAt: row.ended_at,
      deletedAt: row.deleted_at,
      isPinned: row.is_pinned ?? false,
    };
  }

  /**
   * End a conversation
   */
  async end(accountId: string, id: string): Promise<boolean> {
    const result = await this.db.query(
      `UPDATE nexus.conversations
       SET status = 'ended', ended_at = NOW()
       WHERE id = $1 AND account_id = $2 AND status = 'active'`,
      [id, accountId],
    );

    return result.rowCount > 0;
  }

  /**
   * Soft delete a conversation
   */
  async delete(accountId: string, id: string): Promise<boolean> {
    const result = await this.db.query(
      `UPDATE nexus.conversations
       SET deleted_at = NOW()
       WHERE id = $1 AND account_id = $2 AND deleted_at IS NULL`,
      [id, accountId],
    );

    return result.rowCount > 0;
  }

  /**
   * Set pin status for a conversation
   */
  async setPinStatus(
    accountId: string,
    id: string,
    isPinned: boolean,
  ): Promise<Conversation | null> {
    const result = await this.db.query<ConversationRow>(
      `UPDATE nexus.conversations
       SET is_pinned = $1
       WHERE id = $2 AND account_id = $3 AND deleted_at IS NULL
       RETURNING id, account_id, status, title, started_at, ended_at, deleted_at, is_pinned`,
      [isPinned, id, accountId],
    );

    const row = result.rows[0];
    if (!row) return null;

    // Explicitly map snake_case to camelCase to match Conversation interface
    return {
      id: row.id,
      accountId: row.account_id,
      status: row.status as 'active' | 'ended' | 'deleted',
      title: row.title,
      startedAt: row.started_at,
      endedAt: row.ended_at,
      deletedAt: row.deleted_at,
      isPinned: row.is_pinned ?? false,
    };
  }

  /**
   * List pinned conversations for an account
   */
  async listPinned(accountId: string): Promise<readonly ConversationListItem[]> {
    const result = await this.db.query<ConversationListRow>(
      `SELECT c.id, c.account_id, c.status, c.title, c.started_at, c.ended_at, c.deleted_at, c.is_pinned,
              COALESCE(s.cnt, 0) AS message_count,
              lp.content AS last_message_preview,
              COALESCE(s.last_at, c.started_at) AS last_activity_at
       FROM nexus.conversations c
       LEFT JOIN LATERAL (
         SELECT COUNT(*) AS cnt, MAX(created_at) AS last_at
         FROM nexus.messages
         WHERE conversation_id = c.id AND deleted_at IS NULL
       ) s ON true
       LEFT JOIN LATERAL (
         SELECT content FROM nexus.messages
         WHERE conversation_id = c.id AND deleted_at IS NULL
         ORDER BY sequence_no DESC LIMIT 1
       ) lp ON true
       WHERE c.account_id = $1 AND c.deleted_at IS NULL AND c.is_pinned = true
       ORDER BY last_activity_at DESC, c.started_at DESC`,
      [accountId],
    );

    return result.rows.map((r) => ({
      id: r.id,
      accountId: r.account_id,
      status: r.status as 'active' | 'ended' | 'deleted',
      title: r.title,
      startedAt: r.started_at,
      endedAt: r.ended_at,
      deletedAt: r.deleted_at,
      isPinned: r.is_pinned ?? false,
      messageCount: Number(r.message_count) || 0,
      lastMessagePreview: r.last_message_preview ?? undefined,
      lastActivityAt: r.last_activity_at ?? r.started_at,
    }));
  }

  /**
   * Create a share token for a conversation
   */
  async createShareToken(input: CreateShareTokenInput): Promise<ShareToken> {
    const result = await this.db.query<ShareTokenRow>(
      `INSERT INTO nexus.conversation_share_tokens
       (conversation_id, account_id, token_hash, expires_at, max_access)
       VALUES ($1, $2, $3, $4, $5)
       RETURNING id, conversation_id, account_id, token_hash, created_at, expires_at, access_count, max_access, revoked_at`,
      [input.conversationId, input.accountId, input.tokenHash, input.expiresAt, input.maxAccess],
    );

    const row = result.rows[0];
    return {
      id: row.id,
      conversationId: row.conversation_id,
      accountId: row.account_id,
      tokenHash: row.token_hash,
      createdAt: row.created_at,
      expiresAt: row.expires_at || undefined,
      accessCount: row.access_count,
      maxAccess: row.max_access || undefined,
      revokedAt: row.revoked_at || undefined,
    };
  }

  /**
   * Validate a share token and return the conversation if valid
   */
  async validateShareToken(
    tokenHash: string,
  ): Promise<{ conversationId: string; accountId: string } | null> {
    const now = new Date();
    const result = await this.db.query<{ conversation_id: string; account_id: string }>(
      `SELECT conversation_id, account_id
       FROM nexus.conversation_share_tokens
       WHERE token_hash = $1
         AND revoked_at IS NULL
         AND (expires_at IS NULL OR expires_at > $2)
         AND (max_access IS NULL OR access_count < max_access)
       LIMIT 1`,
      [tokenHash, now.toISOString()],
    );

    const row = result.rows[0];
    if (!row) return null;

    // Increment access count
    await this.db.query(
      `UPDATE nexus.conversation_share_tokens
       SET access_count = access_count + 1
       WHERE token_hash = $1`,
      [tokenHash],
    );

    return {
      conversationId: row.conversation_id,
      accountId: row.account_id,
    };
  }

  /**
   * Revoke a share token
   */
  async revokeShareToken(accountId: string, tokenId: string): Promise<boolean> {
    const result = await this.db.query(
      `UPDATE nexus.conversation_share_tokens
       SET revoked_at = NOW()
       WHERE id = $1 AND account_id = $2 AND revoked_at IS NULL`,
      [tokenId, accountId],
    );

    return result.rowCount > 0;
  }

  /**
   * List share tokens for a conversation
   */
  async listShareTokens(conversationId: string, accountId: string): Promise<readonly ShareToken[]> {
    const result = await this.db.query<ShareTokenRow>(
      `SELECT id, conversation_id, account_id, token_hash, created_at, expires_at, access_count, max_access, revoked_at
       FROM nexus.conversation_share_tokens
       WHERE conversation_id = $1 AND account_id = $2
       ORDER BY created_at DESC`,
      [conversationId, accountId],
    );

    return result.rows.map((row) => ({
      id: row.id,
      conversationId: row.conversation_id,
      accountId: row.account_id,
      tokenHash: row.token_hash,
      createdAt: row.created_at,
      expiresAt: row.expires_at || undefined,
      accessCount: row.access_count,
      maxAccess: row.max_access || undefined,
      revokedAt: row.revoked_at || undefined,
    }));
  }
}
