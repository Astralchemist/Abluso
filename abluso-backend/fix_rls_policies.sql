-- Fix RLS policies to allow signup
-- Run this in Supabase SQL Editor

-- Drop existing restrictive policies for users table
DROP POLICY IF EXISTS "Users can view own profile" ON public.users;
DROP POLICY IF EXISTS "Users can update own profile" ON public.users;

-- Create new policies that allow signup
CREATE POLICY "Users can view own profile" ON public.users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update own profile" ON public.users
    FOR UPDATE USING (auth.uid() = id);

-- Allow insert during signup (this is the key fix)
CREATE POLICY "Allow signup for new users" ON public.users
    FOR INSERT WITH CHECK (true);

-- Or alternatively, you can temporarily disable RLS for testing:
-- ALTER TABLE public.users DISABLE ROW LEVEL SECURITY;