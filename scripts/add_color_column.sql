-- Add color column to memos table
ALTER TABLE memos ADD COLUMN IF NOT EXISTS color VARCHAR(7);
