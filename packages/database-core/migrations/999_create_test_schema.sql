-- Create isolated test schema for automated browser testing
-- This schema is completely separate from production data
-- Test accounts and conversations will be created here
-- After tests, the entire schema can be dropped safely

CREATE SCHEMA IF NOT EXISTS nexus_test;

-- Grant usage to public (simplified for development)
GRANT ALL ON SCHEMA nexus_test TO public;

-- Create test-specific tables (mirror of production schema)
CREATE TABLE IF NOT EXISTS nexus_test.accounts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS nexus_test.auth_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id UUID NOT NULL,
    session_token_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    expires_at TIMESTAMPTZ NOT NULL,
    last_seen_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    CONSTRAINT auth_sessions_account_fk FOREIGN KEY (account_id) REFERENCES nexus_test.accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS nexus_test.conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id UUID NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    title TEXT,
    started_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    ended_at TIMESTAMPTZ,
    deleted_at TIMESTAMPTZ,
    is_pinned BOOLEAN NOT NULL DEFAULT false,
    CONSTRAINT conversations_account_fk FOREIGN KEY (account_id) REFERENCES nexus_test.accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS nexus_test.messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL,
    sequence_no INTEGER NOT NULL,
    sender_role TEXT NOT NULL,
    content TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'sent',
    created_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp(),
    deleted_at TIMESTAMPTZ,
    CONSTRAINT messages_conversation_fk FOREIGN KEY (conversation_id) REFERENCES nexus_test.conversations(id) ON DELETE CASCADE
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS accounts_email_idx ON nexus_test.accounts(email);
CREATE INDEX IF NOT EXISTS auth_sessions_account_idx ON nexus_test.auth_sessions(account_id);
CREATE INDEX IF NOT EXISTS auth_sessions_expires_idx ON nexus_test.auth_sessions(expires_at) WHERE revoked_at IS NULL;
CREATE INDEX IF NOT EXISTS conversations_account_idx ON nexus_test.conversations(account_id, started_at DESC) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS conversations_pinned_idx ON nexus_test.conversations(account_id, is_pinned, started_at DESC) WHERE is_pinned = true AND deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS messages_conversation_idx ON nexus_test.messages(conversation_id, sequence_no) WHERE deleted_at IS NULL;
