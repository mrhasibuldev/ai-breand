-- Fix RLS policies to handle NULL authenticated_account_id correctly
-- When authenticated_account_id is NULL, no rows should be returned

DROP POLICY IF EXISTS "Authenticated users can read own account" ON nexus.accounts;
CREATE POLICY "Authenticated users can read own account" ON nexus.accounts
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own account" ON nexus.accounts;
CREATE POLICY "Authenticated users can insert own account" ON nexus.accounts
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own account" ON nexus.accounts;
CREATE POLICY "Authenticated users can update own account" ON nexus.accounts
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can read own profile" ON nexus.user_profiles;
CREATE POLICY "Authenticated users can read own profile" ON nexus.user_profiles
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own profile" ON nexus.user_profiles;
CREATE POLICY "Authenticated users can insert own profile" ON nexus.user_profiles
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own profile" ON nexus.user_profiles;
CREATE POLICY "Authenticated users can update own profile" ON nexus.user_profiles
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can read own conversations" ON nexus.conversations;
CREATE POLICY "Authenticated users can read own conversations" ON nexus.conversations
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own conversations" ON nexus.conversations;
CREATE POLICY "Authenticated users can insert own conversations" ON nexus.conversations
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own conversations" ON nexus.conversations;
CREATE POLICY "Authenticated users can update own conversations" ON nexus.conversations
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can delete own conversations" ON nexus.conversations;
CREATE POLICY "Authenticated users can delete own conversations" ON nexus.conversations
FOR DELETE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can read own conversation messages" ON nexus.messages;
CREATE POLICY "Authenticated users can read own conversation messages" ON nexus.messages
FOR SELECT USING (
    nexus.get_authenticated_account_id() IS NOT NULL AND
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

DROP POLICY IF EXISTS "Authenticated users can insert to own conversations" ON nexus.messages;
CREATE POLICY "Authenticated users can insert to own conversations" ON nexus.messages
FOR INSERT WITH CHECK (
    nexus.get_authenticated_account_id() IS NOT NULL AND
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

DROP POLICY IF EXISTS "Authenticated users can update own messages" ON nexus.messages;
CREATE POLICY "Authenticated users can update own messages" ON nexus.messages
FOR UPDATE USING (
    nexus.get_authenticated_account_id() IS NOT NULL AND
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

DROP POLICY IF EXISTS "Authenticated users can delete own messages" ON nexus.messages;
CREATE POLICY "Authenticated users can delete own messages" ON nexus.messages
FOR DELETE USING (
    nexus.get_authenticated_account_id() IS NOT NULL AND
    conversation_id IN (
        SELECT id FROM nexus.conversations 
        WHERE account_id = nexus.get_authenticated_account_id() AND deleted_at IS NULL
    )
);

DROP POLICY IF EXISTS "Authenticated users can read own memory" ON nexus.memory_records;
CREATE POLICY "Authenticated users can read own memory" ON nexus.memory_records
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own memory" ON nexus.memory_records;
CREATE POLICY "Authenticated users can insert own memory" ON nexus.memory_records
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own memory" ON nexus.memory_records;
CREATE POLICY "Authenticated users can update own memory" ON nexus.memory_records
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can delete own memory" ON nexus.memory_records;
CREATE POLICY "Authenticated users can delete own memory" ON nexus.memory_records
FOR DELETE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can read own library items" ON nexus.library_items;
CREATE POLICY "Authenticated users can read own library items" ON nexus.library_items
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own library items" ON nexus.library_items;
CREATE POLICY "Authenticated users can insert own library items" ON nexus.library_items
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own library items" ON nexus.library_items;
CREATE POLICY "Authenticated users can update own library items" ON nexus.library_items
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can delete own library items" ON nexus.library_items;
CREATE POLICY "Authenticated users can delete own library items" ON nexus.library_items
FOR DELETE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can read own preferences" ON nexus.notification_preferences;
CREATE POLICY "Authenticated users can read own preferences" ON nexus.notification_preferences
FOR SELECT USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can insert own preferences" ON nexus.notification_preferences;
CREATE POLICY "Authenticated users can insert own preferences" ON nexus.notification_preferences
FOR INSERT WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());

DROP POLICY IF EXISTS "Authenticated users can update own preferences" ON nexus.notification_preferences;
CREATE POLICY "Authenticated users can update own preferences" ON nexus.notification_preferences
FOR UPDATE USING (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id())
WITH CHECK (nexus.get_authenticated_account_id() IS NOT NULL AND account_id = nexus.get_authenticated_account_id());
