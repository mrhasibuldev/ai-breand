-- NEXUSAI - CUSTOM AUTHENTICATION RLS POLICIES
-- Adapts RLS to work with NexusAI's custom auth_sessions table
-- Uses transaction-scoped session variable for authenticated account_id

-- ============================================
-- ENABLE RLS ON ALL USER-OWNED TABLES
-- ============================================

ALTER TABLE nexus.accounts ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.memory_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.library_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE nexus.notification_preferences ENABLE ROW LEVEL SECURITY;

-- ============================================
-- CREATE FUNCTION TO SET AUTHENTICATED ACCOUNT ID
-- ============================================

CREATE OR REPLACE FUNCTION nexus.set_authenticated_account(account_id uuid)
RETURNS void AS $$
BEGIN
    PERFORM set_config('nexus.authenticated_account_id', account_id::text, true);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================
-- CREATE FUNCTION TO GET AUTHENTICATED ACCOUNT ID
-- ============================================

CREATE OR REPLACE FUNCTION nexus.get_authenticated_account_id()
RETURNS uuid AS $$
BEGIN
    RETURN current_setting('nexus.authenticated_account_id', true)::uuid;
EXCEPTION WHEN OTHERS THEN
    RETURN NULL::uuid;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================
-- CLEAR AUTHENTICATED ACCOUNT AT TRANSACTION END
-- ============================================

CREATE OR REPLACE FUNCTION nexus.clear_authenticated_account()
RETURNS void AS $$
BEGIN
    PERFORM set_config('nexus.authenticated_account_id', '', true);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================
-- DROP EXISTING SUPABASE-STYLE POLICIES
-- ============================================

DROP POLICY IF EXISTS "Users can read own account" ON nexus.accounts;
DROP POLICY IF EXISTS "Users can insert own account" ON nexus.accounts;
DROP POLICY IF EXISTS "Users can update own account" ON nexus.accounts;

DROP POLICY IF EXISTS "Users can read own profile" ON nexus.user_profiles;
DROP POLICY IF EXISTS "Users can insert own profile" ON nexus.user_profiles;
DROP POLICY IF EXISTS "Users can update own profile" ON nexus.user_profiles;

DROP POLICY IF EXISTS "Users can read own conversations" ON nexus.conversations;
DROP POLICY IF EXISTS "Users can insert own conversations" ON nexus.conversations;
DROP POLICY IF EXISTS "Users can update own conversations" ON nexus.conversations;
DROP POLICY IF EXISTS "Users can delete own conversations" ON nexus.conversations;

DROP POLICY IF EXISTS "Users can read own conversation messages" ON nexus.messages;
DROP POLICY IF EXISTS "Users can insert to own conversations" ON nexus.messages;
DROP POLICY IF EXISTS "Users can update own messages" ON nexus.messages;
DROP POLICY IF EXISTS "Users can delete own messages" ON nexus.messages;

DROP POLICY IF EXISTS "Users can read own memory" ON nexus.memory_records;
DROP POLICY IF EXISTS "Users can insert own memory" ON nexus.memory_records;
DROP POLICY IF EXISTS "Users can update own memory" ON nexus.memory_records;
DROP POLICY IF EXISTS "Users can delete own memory" ON nexus.memory_records;

DROP POLICY IF EXISTS "Users can read own library items" ON nexus.library_items;
DROP POLICY IF EXISTS "Users can insert own library items" ON nexus.library_items;
DROP POLICY IF EXISTS "Users can update own library items" ON nexus.library_items;
DROP POLICY IF EXISTS "Users can delete own library items" ON nexus.library_items;

DROP POLICY IF EXISTS "Users can read own preferences" ON nexus.notification_preferences;
DROP POLICY IF EXISTS "Users can insert own preferences" ON nexus.notification_preferences;
DROP POLICY IF EXISTS "Users can update own preferences" ON nexus.notification_preferences;

-- ============================================
-- CREATE NEW CUSTOM AUTH POLICIES
-- ============================================

-- ACCOUNTS POLICIES
CREATE POLICY "Authenticated users can read own account" ON nexus.accounts
FOR SELECT USING (id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own account" ON nexus.accounts
FOR INSERT WITH CHECK (id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own account" ON nexus.accounts
FOR UPDATE USING (id = nexus.get_authenticated_account_id())
WITH CHECK (id = nexus.get_authenticated_account_id());

-- USER PROFILES POLICIES
CREATE POLICY "Authenticated users can read own profile" ON nexus.user_profiles
FOR SELECT USING (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own profile" ON nexus.user_profiles
FOR INSERT WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own profile" ON nexus.user_profiles
FOR UPDATE USING (account_id = nexus.get_authenticated_account_id())
WITH CHECK (account_id = nexus.get_authenticated_account_id());

-- CONVERSATIONS POLICIES
CREATE POLICY "Authenticated users can read own conversations" ON nexus.conversations
FOR SELECT USING (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own conversations" ON nexus.conversations
FOR INSERT WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own conversations" ON nexus.conversations
FOR UPDATE USING (account_id = nexus.get_authenticated_account_id())
WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can delete own conversations" ON nexus.conversations
FOR DELETE USING (account_id = nexus.get_authenticated_account_id());

-- MESSAGES POLICIES (via conversation ownership)
CREATE POLICY "Authenticated users can read own conversation messages" ON nexus.messages
FOR SELECT USING (
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

CREATE POLICY "Authenticated users can insert to own conversations" ON nexus.messages
FOR INSERT WITH CHECK (
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

CREATE POLICY "Authenticated users can update own messages" ON nexus.messages
FOR UPDATE USING (
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

CREATE POLICY "Authenticated users can delete own messages" ON nexus.messages
FOR DELETE USING (
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

-- MEMORY RECORDS POLICIES
CREATE POLICY "Authenticated users can read own memory" ON nexus.memory_records
FOR SELECT USING (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own memory" ON nexus.memory_records
FOR INSERT WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own memory" ON nexus.memory_records
FOR UPDATE USING (account_id = nexus.get_authenticated_account_id())
WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can delete own memory" ON nexus.memory_records
FOR DELETE USING (account_id = nexus.get_authenticated_account_id());

-- LIBRARY ITEMS POLICIES
CREATE POLICY "Authenticated users can read own library items" ON nexus.library_items
FOR SELECT USING (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own library items" ON nexus.library_items
FOR INSERT WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own library items" ON nexus.library_items
FOR UPDATE USING (account_id = nexus.get_authenticated_account_id())
WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can delete own library items" ON nexus.library_items
FOR DELETE USING (account_id = nexus.get_authenticated_account_id());

-- NOTIFICATION PREFERENCES POLICIES
CREATE POLICY "Authenticated users can read own preferences" ON nexus.notification_preferences
FOR SELECT USING (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can insert own preferences" ON nexus.notification_preferences
FOR INSERT WITH CHECK (account_id = nexus.get_authenticated_account_id());

CREATE POLICY "Authenticated users can update own preferences" ON nexus.notification_preferences
FOR UPDATE USING (account_id = nexus.get_authenticated_account_id())
WITH CHECK (account_id = nexus.get_authenticated_account_id());

-- ============================================
-- VERIFICATION QUERY
-- ============================================

SELECT 
  schemaname,
  tablename,
  policyname,
  permissive,
  roles,
  cmd
FROM pg_policies 
WHERE schemaname = 'nexus'
ORDER BY tablename, policyname;
