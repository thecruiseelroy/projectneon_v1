-- Supabase Memory System Schema
-- Run this in your Supabase SQL Editor to create the memory tables

-- Create the scraped_content table
CREATE TABLE IF NOT EXISTS scraped_content (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    meta TEXT,
    content TEXT,
    schema JSONB DEFAULT '{}',
    domain TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status TEXT DEFAULT 'scraped' CHECK (status IN ('discovered', 'scraped', 'failed'))
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_scraped_content_url ON scraped_content(url);
CREATE INDEX IF NOT EXISTS idx_scraped_content_domain ON scraped_content(domain);
CREATE INDEX IF NOT EXISTS idx_scraped_content_status ON scraped_content(status);
CREATE INDEX IF NOT EXISTS idx_scraped_content_created_at ON scraped_content(created_at);

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to automatically update updated_at
CREATE TRIGGER update_scraped_content_updated_at
    BEFORE UPDATE ON scraped_content
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Create a view for easy domain-based queries
CREATE OR REPLACE VIEW domain_stats AS
SELECT
    domain,
    COUNT(*) as total_pages,
    COUNT(CASE WHEN status = 'scraped' THEN 1 END) as scraped_pages,
    COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed_pages,
    COUNT(CASE WHEN status = 'discovered' THEN 1 END) as discovered_pages,
    MAX(created_at) as last_updated
FROM scraped_content
GROUP BY domain;

-- Enable Row Level Security (RLS)
ALTER TABLE scraped_content ENABLE ROW LEVEL SECURITY;

-- Create policy to allow all operations for service role (for backend)
CREATE POLICY "Enable all operations for service role" ON scraped_content
    FOR ALL USING (true);

-- Create the prompts table
CREATE TABLE IF NOT EXISTS prompts (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    tags TEXT[] DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance on prompts
CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts(created_at);
CREATE INDEX IF NOT EXISTS idx_prompts_title ON prompts(title);

-- Create trigger to automatically update updated_at for prompts
CREATE TRIGGER update_prompts_updated_at
    BEFORE UPDATE ON prompts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS) for prompts
ALTER TABLE prompts ENABLE ROW LEVEL SECURITY;

-- Create policy to allow all operations for service role (for backend)
CREATE POLICY "Enable all operations for service role" ON prompts
    FOR ALL USING (true);