-- Create a SECURITY DEFINER function for safe account creation
-- This function allows unauthenticated registration while maintaining security

CREATE OR REPLACE FUNCTION nexus.create_account(
    p_auth_issuer TEXT,
    p_auth_subject TEXT,
    p_email_normalized TEXT,
    p_password_hash TEXT
) RETURNS UUID
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = nexus, pg_catalog
AS $$
DECLARE
    v_account_id UUID;
    v_email_count INTEGER;
BEGIN
    -- Validate inputs
    IF p_auth_issuer IS NULL OR p_auth_issuer = '' THEN
        RAISE EXCEPTION 'auth_issuer is required';
    END IF;
    
    IF p_auth_subject IS NULL OR p_auth_subject = '' THEN
        RAISE EXCEPTION 'auth_subject is required';
    END IF;
    
    IF p_email_normalized IS NULL OR p_email_normalized = '' THEN
        RAISE EXCEPTION 'email_normalized is required';
    END IF;
    
    IF p_password_hash IS NULL OR p_password_hash = '' THEN
        RAISE EXCEPTION 'password_hash is required';
    END IF;
    
    -- Check for duplicate email
    SELECT COUNT(*) INTO v_email_count
    FROM nexus.accounts
    WHERE email_normalized = p_email_normalized
    AND deleted_at IS NULL;
    
    IF v_email_count > 0 THEN
        RAISE EXCEPTION 'Email already registered';
    END IF;
    
    -- Insert the new account
    INSERT INTO nexus.accounts (
        auth_issuer,
        auth_subject,
        email_normalized,
        password_hash,
        status
    ) VALUES (
        p_auth_issuer,
        p_auth_subject,
        p_email_normalized,
        p_password_hash,
        'active'
    ) RETURNING id INTO v_account_id;
    
    RETURN v_account_id;
END;
$$;

-- Grant EXECUTE permission to the application role
GRANT EXECUTE ON FUNCTION nexus.create_account(TEXT, TEXT, TEXT, TEXT) TO nexus_app_role;
