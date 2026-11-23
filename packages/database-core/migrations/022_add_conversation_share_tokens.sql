-- Migration 022: Add conversation share tokens table
-- Enables secure sharing with token-based access control

CREATE TABLE IF NOT EXISTS nexus.conversation_share_tokens (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id uuid NOT NULL,
    account_id uuid NOT NULL,
    token_hash text NOT NULL UNIQUE,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz,
    access_count integer NOT NULL DEFAULT 0,
    max_access integer,
    revoked_at timestamptz,
    CONSTRAINT share_tokens_conversation_fk FOREIGN KEY (conversation_id)
        REFERENCES nexus.conversations (id) ON DELETE CASCADE,
    CONSTRAINT share_tokens_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts (id) ON DELETE CASCADE,
    CONSTRAINT share_tokens_max_access_ck CHECK (max_access IS NULL OR max_access > 0),
    CONSTRAINT share_tokens_access_count_ck CHECK (access_count >= 0),
    CONSTRAINT share_tokens_revoked_state_ck CHECK (revoked_at IS NULL OR expires_at IS NULL OR expires_at > revoked_at)
);

-- Index for token lookup
CREATE INDEX IF NOT EXISTS share_tokens_token_hash_idx
ON nexus.conversation_share_tokens (token_hash) WHERE revoked_at IS NULL;

-- Index for account's shares
CREATE INDEX IF NOT EXISTS share_tokens_account_idx
ON nexus.conversation_share_tokens (account_id, created_at DESC);

-- Index for conversation shares
CREATE INDEX IF NOT EXISTS share_tokens_conversation_idx
ON nexus.conversation_share_tokens (conversation_id, created_at DESC);
