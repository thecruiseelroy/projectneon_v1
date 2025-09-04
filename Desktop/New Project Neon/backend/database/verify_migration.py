#!/usr/bin/env python3
"""
Verify that prompts migration to Supabase was successful
"""
import json
from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler

def verify_migration():
    """Verify that prompts are accessible from Supabase"""
    print("🔍 Verifying prompt migration to Supabase...")

    # Load config
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False

    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    if not supabase_url or not supabase_key:
        print("❌ Supabase configuration not found")
        return False

    # Initialize handler
    try:
        handler = SupabaseMemoryHandler(supabase_url, supabase_key)
        print("✅ Connected to Supabase")
    except Exception as e:
        print(f"❌ Failed to connect to Supabase: {e}")
        return False

    # Get all prompts from Supabase
    try:
        prompts = handler.get_all_prompts()
        print(f"✅ Successfully retrieved {len(prompts)} prompts from Supabase:")

        for i, prompt in enumerate(prompts, 1):
            print(f"  {i}. {prompt['title'][:60]}... (ID: {prompt['id']})")
            print(f"     Created: {prompt['created_at']}")

        if len(prompts) == 0:
            print("⚠️  No prompts found in Supabase")
        else:
            print(f"\n🎉 Migration successful! {len(prompts)} prompts are now stored in Supabase.")
            print("   These prompts will be available in the frontend prompt library.")

        return True

    except Exception as e:
        print(f"❌ Error retrieving prompts from Supabase: {e}")
        return False

if __name__ == "__main__":
    verify_migration()
