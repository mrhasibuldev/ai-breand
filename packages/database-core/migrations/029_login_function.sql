-- Create a SECURITY DEFINER function for account lookup during login
-- This allows unauthenticated email lookup for login verification while maintaining security

CREATE OR REPLACE FUNCTION nexus.get_account_for_login(p_email_normalized TEXT)
RETURNS TABLE (
  id UUID,
  email_normalized TEXT,
  password_hash TEXT,
  status TEXT
)
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = nexus, pg_catalog
AS $$
BEGIN
    RETURN QUERY
    SELECT a.id, a.email_normalized::TEXT, a.password_hash::TEXT, a.status::TEXT
    FROM nexus.accounts a
    WHERE a.email_normalized = p_email_normalized
    AND a.deleted_at IS NULL;
END;
$$;

-- Grant EXECUTE permission to the application role
GRANT EXECUTE ON FUNCTION nexus.get_account_for_login(TEXT) TO nexus_app_role;
