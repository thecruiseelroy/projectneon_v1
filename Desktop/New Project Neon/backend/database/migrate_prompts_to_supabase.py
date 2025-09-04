#!/usr/bin/env python3
"""
Migration script to move existing prompts from JSON files to Supabase
"""
import json
import os
import sys
from datetime import datetime
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler


def load_config():
    """Load configuration from config.json"""
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading config.json: {e}")
        return None


def get_existing_prompts_from_files():
    """Get all existing prompts from JSON files"""
    prompts_folder = "Prompts"
    prompts = []

    if not os.path.exists(prompts_folder):
        print(f"⚠️  Prompts folder '{prompts_folder}' does not exist")
        return prompts

    try:
        for filename in os.listdir(prompts_folder):
            if filename.endswith('.json'):
                file_path = os.path.join(prompts_folder, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        prompt_data = json.load(f)
                        prompts.append(prompt_data)
                        print(f"📄 Loaded prompt: {prompt_data.get('title', 'Untitled')[:50]}...")
                except Exception as e:
                    print(f"❌ Error reading prompt file {filename}: {e}")
                    continue
    except Exception as e:
        print(f"❌ Error accessing prompts folder: {e}")

    return prompts


def migrate_prompts_to_supabase():
    """Migrate existing prompts to Supabase"""
    print("🚀 Starting prompt migration to Supabase...")

    # Load configuration
    config = load_config()
    if not config:
        return False

    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    if not supabase_url or not supabase_key or supabase_url == "YOUR_SUPABASE_URL_HERE":
        print("❌ Supabase configuration not found or incomplete")
        return False

    # Initialize Supabase handler
    try:
        handler = SupabaseMemoryHandler(supabase_url, supabase_key)
        print("✅ Connected to Supabase")
    except Exception as e:
        print(f"❌ Failed to connect to Supabase: {e}")
        return False

    # Get existing prompts from files
    existing_prompts = get_existing_prompts_from_files()
    print(f"📊 Found {len(existing_prompts)} prompts in JSON files")

    if not existing_prompts:
        print("ℹ️  No prompts to migrate")
        return True

    # Check existing prompts in Supabase
    try:
        supabase_prompts = handler.get_all_prompts()
        supabase_ids = {p['id'] for p in supabase_prompts}
        print(f"📊 Found {len(supabase_prompts)} prompts already in Supabase")
    except Exception as e:
        print(f"❌ Error checking existing Supabase prompts: {e}")
        return False

    # Migrate prompts that don't already exist
    migrated_count = 0
    skipped_count = 0

    for prompt in existing_prompts:
        prompt_id = prompt.get('id')
        if not prompt_id:
            print(f"⚠️  Skipping prompt without ID: {prompt.get('title', 'Untitled')[:30]}...")
            continue

        if prompt_id in supabase_ids:
            print(f"⏭️  Skipping existing prompt: {prompt.get('title', 'Untitled')[:50]}...")
            skipped_count += 1
            continue

        # Migrate the prompt
        try:
            success = handler.save_prompt(prompt)
            if success:
                print(f"✅ Migrated prompt: {prompt.get('title', 'Untitled')[:50]}...")
                migrated_count += 1
            else:
                print(f"❌ Failed to migrate prompt: {prompt.get('title', 'Untitled')[:50]}...")
        except Exception as e:
            print(f"❌ Error migrating prompt {prompt_id}: {e}")

    print(f"\n📈 Migration Summary:")
    print(f"   ✅ Migrated: {migrated_count} prompts")
    print(f"   ⏭️  Skipped: {skipped_count} prompts (already exist)")
    print(f"   📊 Total processed: {len(existing_prompts)} prompts")

    if migrated_count > 0:
        print("\n🎉 Migration completed successfully!")
        print("   Your prompts are now stored in Supabase and will be available in the frontend.")
    else:
        print("\nℹ️  All prompts were already migrated or none needed migration.")

    return True


if __name__ == "__main__":
    success = migrate_prompts_to_supabase()
    exit(0 if success else 1)
