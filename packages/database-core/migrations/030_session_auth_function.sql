-- Create a SECURITY DEFINER function for session lookup
-- This allows authenticated session lookup while maintaining security

CREATE OR REPLACE FUNCTION nexus.get_session_for_auth(p_session_id UUID)
RETURNS TABLE (
  id UUID,
  account_id UUID,
  session_token_hash TEXT,
  expires_at TIMESTAMP WITH TIME ZONE,
  revoked_at TIMESTAMP WITH TIME ZONE,
  email_normalized TEXT,
  status TEXT
)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = nexus, pg_catalog
AS $$
BEGIN
    RETURN QUERY
    SELECT s.id, s.account_id, s.session_token_hash::TEXT, s.expires_at, s.revoked_at, a.email_normalized::TEXT, a.status::TEXT
    FROM nexus.auth_sessions s
    JOIN nexus.accounts a ON s.account_id = a.id
    WHERE s.id = p_session_id
    AND s.revoked_at IS NULL
    AND s.expires_at > NOW();
END;
$$;

-- Grant EXECUTE permission to the application role
GRANT EXECUTE ON FUNCTION nexus.get_session_for_auth(UUID) TO nexus_app_role;
