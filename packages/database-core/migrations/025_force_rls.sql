-- FORCE RLS to prevent table owner bypass
-- This ensures RLS policies are enforced even for table owners

ALTER TABLE nexus.accounts FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.user_profiles FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.conversations FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.messages FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.memory_records FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.library_items FORCE ROW LEVEL SECURITY;
ALTER TABLE nexus.notification_preferences FORCE ROW LEVEL SECURITY;
