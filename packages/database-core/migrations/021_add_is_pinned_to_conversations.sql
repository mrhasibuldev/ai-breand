-- Migration 021: Add is_pinned column to conversations table
-- Allows users to pin conversations for quick access

-- Add is_pinned column (non-nullable with default false for backward compatibility)
ALTER TABLE nexus.conversations
ADD COLUMN IF NOT EXISTS is_pinned boolean NOT NULL DEFAULT false;

-- Create index for efficient pinned queries
CREATE INDEX IF NOT EXISTS conversations_pinned_idx
ON nexus.conversations (account_id, is_pinned, last_activity_at DESC)
WHERE is_pinned = true;
