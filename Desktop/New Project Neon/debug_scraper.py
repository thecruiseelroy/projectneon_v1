#!/usr/bin/env python3
"""Debug WebScraper initialization"""

import sys
import os
sys.path.append('backend')

from backend.scraping.web_scraper import WebScraper

def debug_scraper():
    print("🔍 Debugging WebScraper initialization...")

    # Create WebScraper instance
    scraper = WebScraper()

    print(f"✅ WebScraper created")
    print(f"📊 use_supabase: {scraper.use_supabase}")
    print(f"🔗 supabase_handler exists: {scraper.supabase_handler is not None}")

    # Test connection
    if scraper.supabase_handler:
        print("🔄 Testing Supabase connection...")
        count = scraper.supabase_handler.get_data_count()
        print(f"📊 Current Supabase records: {count}")

        connection_ok = scraper.check_supabase_connection()
        print(f"🔗 Supabase connection check: {connection_ok}")
    else:
        print("❌ Supabase handler not initialized")
        connection_ok = False

    # Test a simple URL save
    if connection_ok:
        print("🧪 Testing URL save...")
        test_url = "https://example.com/test"
        result = scraper.save_discovered_url(test_url)
        print(f"💾 Save discovered URL result: {result}")

        if result:
            # Clean up test URL
            delete_result = scraper.supabase_handler.delete_by_url(test_url)
            print(f"🗑️ Cleaned up test URL: {delete_result}")

if __name__ == '__main__':
    debug_scraper()
