"""
Migration script to move existing CSV data to Supabase
"""
import os
import csv
import json
import sys
from pathlib import Path
from typing import Dict, List


def load_config():
    """Load configuration from config.json"""
    try:
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
        return config
    except Exception as e:
        print(f"Error loading config: {e}")
        return None


def load_csv_data(csv_path: str) -> List[Dict]:
    """Load data from a CSV file"""
    data = []
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Clean up the data
                cleaned_row = {}
                for key, value in row.items():
                    if value is None:
                        cleaned_row[key] = ""
                    else:
                        cleaned_row[key] = str(value).strip()

                # Ensure required fields exist
                if 'url' not in cleaned_row or not cleaned_row['url']:
                    print(f"Skipping row without URL in {csv_path}")
                    continue

                # Set defaults for missing fields
                cleaned_row.setdefault('title', '')
                cleaned_row.setdefault('meta', '')
                cleaned_row.setdefault('content', '')
                cleaned_row.setdefault('schema', '{}')

                # Try to parse schema if it's a string
                if isinstance(cleaned_row['schema'], str):
                    try:
                        cleaned_row['schema'] = json.loads(cleaned_row['schema'])
                    except:
                        cleaned_row['schema'] = {}

                data.append(cleaned_row)

        print(f"Loaded {len(data)} rows from {csv_path}")
        return data

    except Exception as e:
        print(f"Error loading CSV {csv_path}: {e}")
        return []


def migrate_csv_to_supabase(csv_path: str, supabase_handler, domain: str):
    """Migrate data from a single CSV file to Supabase"""
    print(f"\n🔄 Migrating {csv_path} to Supabase...")

    # Load data from CSV
    csv_data = load_csv_data(csv_path)

    if not csv_data:
        print(f"⚠️  No data found in {csv_path}, skipping...")
        return 0

    # Insert data into Supabase
    migrated_count = 0
    for row in csv_data:
        # Add domain if not present
        if 'domain' not in row or not row['domain']:
            row['domain'] = domain

        # Ensure status is set
        row['status'] = 'scraped'

        # Save to Supabase
        success = supabase_handler.save_data(row)
        if success:
            migrated_count += 1
        else:
            print(f"❌ Failed to migrate row: {row.get('url', 'unknown')}")

    print(f"✅ Migrated {migrated_count}/{len(csv_data)} rows from {csv_path}")
    return migrated_count


def main():
    """Main migration function"""
    print("🚀 Starting CSV to Supabase migration...")

    # Load configuration
    config = load_config()
    if not config:
        print("❌ Failed to load configuration")
        return

    # Check if Supabase is configured
    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    if not supabase_url or not supabase_key or supabase_url == "YOUR_SUPABASE_URL_HERE":
        print("❌ Supabase not properly configured in config.json")
        print("Please update the 'supabase' section with your actual URL and service role key")
        return

    # Initialize Supabase handler
    try:
        from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
        supabase_handler = SupabaseMemoryHandler(supabase_url, supabase_key)
        print("✅ Connected to Supabase")
    except Exception as e:
        print(f"❌ Failed to initialize Supabase handler: {e}")
        return

    # Check memory directory
    memory_dir = Path('memory')
    if not memory_dir.exists():
        print("❌ Memory directory not found")
        return

    # Get all CSV files
    csv_files = list(memory_dir.glob('*.csv'))
    if not csv_files:
        print("⚠️  No CSV files found in memory directory")
        return

    print(f"📁 Found {len(csv_files)} CSV files to migrate")

    # Migrate each CSV file
    total_migrated = 0
    successful_files = 0

    for csv_file in csv_files:
        domain = csv_file.stem  # Remove .csv extension to get domain name

        try:
            migrated = migrate_csv_to_supabase(str(csv_file), supabase_handler, domain)
            total_migrated += migrated

            if migrated > 0:
                successful_files += 1

        except Exception as e:
            print(f"❌ Error migrating {csv_file}: {e}")

    # Print summary
    print("\n📊 Migration Summary:")
    print(f"   Total CSV files processed: {len(csv_files)}")
    print(f"   Successful migrations: {successful_files}")
    print(f"   Total rows migrated: {total_migrated}")

    # Get final Supabase stats
    try:
        final_count = supabase_handler.get_data_count()
        domain_count = supabase_handler.get_domain_count()
        print(f"   Final Supabase records: {final_count}")
        print(f"   Final Supabase domains: {domain_count}")
    except Exception as e:
        print(f"⚠️  Could not get final Supabase stats: {e}")

    if successful_files > 0:
        print("\n✅ Migration completed successfully!")
        print("\nNext steps:")
        print("1. Update config.json to set 'use_supabase_memory': true")
        print("2. Restart your application to use Supabase memory")
        print("3. Optionally, you can delete the local CSV files after verifying the migration")
    else:
        print("\n❌ Migration completed with errors. Please check the output above.")


if __name__ == "__main__":
    main()
