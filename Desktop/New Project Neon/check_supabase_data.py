#!/usr/bin/env python3
"""
Check what's actually in Supabase
"""
import sys
import os
sys.path.append('.')

import json
from supabase import create_client
from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler

def main():
    print("🔍 CHECKING SUPABASE DATA...")
    print("=" * 50)

    # Load config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return

    supabase_url = config.get('supabase', {}).get('url')
    supabase_key = config.get('supabase', {}).get('service_role_key')

    if not supabase_url or not supabase_key:
        print("❌ Supabase URL or key not found in config")
        return

    print(f"📡 Connecting to Supabase...")
    try:
        # Initialize handler
        handler = SupabaseMemoryHandler(supabase_url, supabase_key)
        print("✅ Connected to Supabase")

        # Get all domains
        print("\n📊 DOMAINS IN SUPABASE:")
        domains = handler.get_all_domains()
        print(f"Found {len(domains)} domains:")
        for domain in domains:
            print(f"  - {domain}")

        # Get all data directly
        print("\n📋 ALL URLS IN SUPABASE:")
        supabase = create_client(supabase_url, supabase_key)
        result = supabase.table('scraped_content').select('url, title, domain, status').execute()

        if result.data:
            print(f"Total records: {len(result.data)}")
            print()

            # Group by domain
            by_domain = {}
            for record in result.data:
                domain = record.get('domain', 'unknown')
                if domain not in by_domain:
                    by_domain[domain] = []
                by_domain[domain].append(record)

            # Show summary by domain
            for domain, records in by_domain.items():
                print(f"🌐 {domain}: {len(records)} URLs")
                for i, record in enumerate(records[:3], 1):  # Show first 3 per domain
                    url = record.get('url', 'N/A')
                    title = record.get('title', 'N/A')[:40]
                    status = record.get('status', 'N/A')
                    print(f"  {i}. {url}")
                    print(f"     Title: {title}...")
                    print(f"     Status: {status}")
                if len(records) > 3:
                    print(f"     ... and {len(records) - 3} more")
                print()

        else:
            print("❌ No data found in Supabase!")
            print("This explains why nothing is showing up!")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
