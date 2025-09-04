#!/usr/bin/env python3
"""
Script to create the prompts table in Supabase
"""
import json
import os
from supabase import create_client, Client


def create_prompts_table():
    """Create the prompts table in Supabase"""
    print("🚀 Creating prompts table in Supabase...")

    # Load configuration
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error loading config.json: {e}")
        return False

    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    if not supabase_url or not supabase_key or supabase_url == "YOUR_SUPABASE_URL_HERE":
        print("❌ Supabase configuration not found or incomplete")
        return False

    # Initialize Supabase client
    try:
        supabase: Client = create_client(supabase_url, supabase_key)
        print("✅ Connected to Supabase")
    except Exception as e:
        print(f"❌ Failed to connect to Supabase: {e}")
        return False

    # Create the prompts table
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS prompts (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        tags TEXT[] DEFAULT '{}',
        created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
    );
    """

    try:
        result = supabase.rpc('exec_sql', {'sql': create_table_sql})
        print("✅ Prompts table created successfully")
    except Exception as e:
        print(f"❌ Error creating prompts table: {e}")

        # Try alternative approach using direct table creation
        try:
            # First, let's check if we can create a test record to see if table exists
            test_result = supabase.table('prompts').select('*').limit(1).execute()
            print("✅ Prompts table already exists")
            return True
        except Exception as e2:
            print(f"❌ Prompts table doesn't exist and couldn't be created: {e2}")

            # Try to create the table using a different approach
            try:
                # Insert a dummy record to create the table
                dummy_data = {
                    'id': 'test',
                    'title': 'Test Prompt',
                    'content': 'This is a test prompt',
                    'created_at': '2024-01-01T00:00:00Z',
                    'updated_at': '2024-01-01T00:00:00Z'
                }
                result = supabase.table('prompts').insert(dummy_data).execute()
                print("✅ Prompts table created successfully (via dummy insert)")
                # Clean up the dummy record
                supabase.table('prompts').delete().eq('id', 'test').execute()
                return True
            except Exception as e3:
                print(f"❌ Failed to create prompts table: {e3}")
                return False

    # Create indexes
    try:
        index_sql = """
        CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts(created_at);
        CREATE INDEX IF NOT EXISTS idx_prompts_title ON prompts(title);
        """
        supabase.rpc('exec_sql', {'sql': index_sql})
        print("✅ Indexes created successfully")
    except Exception as e:
        print(f"⚠️  Warning: Could not create indexes: {e}")

    # Enable RLS
    try:
        rls_sql = "ALTER TABLE prompts ENABLE ROW LEVEL SECURITY;"
        supabase.rpc('exec_sql', {'sql': rls_sql})
        print("✅ Row Level Security enabled")
    except Exception as e:
        print(f"⚠️  Warning: Could not enable RLS: {e}")

    # Create policy
    try:
        policy_sql = """
        CREATE POLICY "Enable all operations for service role" ON prompts
        FOR ALL USING (true);
        """
        supabase.rpc('exec_sql', {'sql': policy_sql})
        print("✅ Policy created successfully")
    except Exception as e:
        print(f"⚠️  Warning: Could not create policy: {e}")

    # Update existing prompts to include tags field if they don't have it
    try:
        update_sql = """
        UPDATE prompts
        SET tags = '{}'
        WHERE tags IS NULL OR tags = '[]'::text[];
        """
        supabase.rpc('exec_sql', {'sql': update_sql})
        print("✅ Existing prompts updated with tags field")
    except Exception as e:
        print(f"⚠️  Warning: Could not update existing prompts: {e}")

    print("\n🎉 Prompts table setup completed!")
    return True


if __name__ == "__main__":
    success = create_prompts_table()
    exit(0 if success else 1)
