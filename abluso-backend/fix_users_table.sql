-- Fix users table to add email column
-- This needs to be run in Supabase SQL Editor

-- Add email column to users table
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS email VARCHAR(255) UNIQUE;

-- Create index for email lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON public.users(email);

-- Update the users table to make email not null after adding it
-- (We'll handle this with a data migration if needed)