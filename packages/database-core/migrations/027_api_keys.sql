-- NexusAI API Keys Table
-- Stores API keys for public model access

CREATE TABLE IF NOT EXISTS nexus.api_keys (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id uuid NOT NULL,
    key_hash text NOT NULL UNIQUE,
    key_prefix text NOT NULL,
    name text NOT NULL,
    scope text[] DEFAULT ARRAY['read', 'write'],
    status text NOT NULL DEFAULT 'active',
    last_used_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz,
    revoked_at timestamptz,
    rate_limit_per_minute integer DEFAULT 60,
    rate_limit_per_day integer DEFAULT 1000,
    metadata jsonb DEFAULT '{}'::jsonb,
    CONSTRAINT api_keys_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts (id) ON DELETE CASCADE,
    CONSTRAINT api_keys_status_ck CHECK (status IN ('active', 'revoked', 'expired')),
    CONSTRAINT api_keys_expires_check CHECK (expires_at IS NULL OR expires_at > created_at)
);

CREATE INDEX IF NOT EXISTS api_keys_account_idx ON nexus.api_keys (account_id);
CREATE INDEX IF NOT EXISTS api_keys_key_hash_idx ON nexus.api_keys (key_hash);
CREATE INDEX IF NOT EXISTS api_keys_status_idx ON nexus.api_keys (status);

-- API Usage Tracking Table
CREATE TABLE IF NOT EXISTS nexus.api_usage (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    api_key_id uuid NOT NULL,
    account_id uuid NOT NULL,
    model_id text NOT NULL,
    endpoint text NOT NULL,
    request_tokens integer DEFAULT 0,
    response_tokens integer DEFAULT 0,
    total_tokens integer DEFAULT 0,
    status text NOT NULL DEFAULT 'success',
    error_code text,
    latency_ms integer,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT api_usage_api_key_fk FOREIGN KEY (api_key_id)
        REFERENCES nexus.api_keys (id) ON DELETE SET NULL,
    CONSTRAINT api_usage_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts (id) ON DELETE CASCADE,
    CONSTRAINT api_usage_status_ck CHECK (status IN ('success', 'error', 'rate_limited', 'invalid'))
);

CREATE INDEX IF NOT EXISTS api_usage_api_key_idx ON nexus.api_usage (api_key_id);
CREATE INDEX IF NOT EXISTS api_usage_account_idx ON nexus.api_usage (account_id);
CREATE INDEX IF NOT EXISTS api_usage_created_at_idx ON nexus.api_usage (created_at DESC);
