#!/usr/bin/env python3
"""Test Supabase connection and operations"""

import sys
import os
sys.path.append('backend')

from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
import json

def test_supabase_connection():
    # Load config
    config_path = 'config.json'
    with open(config_path, 'r') as f:
        config = json.load(f)

    supabase_config = config.get('supabase', {})
    supabase_url = supabase_config.get('url')
    supabase_key = supabase_config.get('service_role_key')

    print(f'Supabase URL: {supabase_url}')
    print(f'Supabase Key configured: {bool(supabase_key)}')

    if supabase_url and supabase_key:
        try:
            handler = SupabaseMemoryHandler(supabase_url, supabase_key)

            # Test connection
            count = handler.get_data_count()
            print(f'✅ Supabase connection successful! Current records: {count}')

            # Test domains
            domains = handler.get_all_domains()
            print(f'📋 Available domains: {domains}')

            # Test a simple save
            test_data = {
                'title': 'Test Connection',
                'url': 'https://test-connection.com',
                'meta': 'Test',
                'content': 'This is a test to verify Supabase connection',
                'schema': '{}',
                'domain': 'test-connection.com'
            }

            result = handler.save_data(test_data, 'test-connection.com')
            print(f'✅ Test save result: {result}')

            if result:
                # Clean up test data
                delete_result = handler.delete_by_url('https://test-connection.com')
                print(f'🗑️ Test data cleanup: {delete_result}')

        except Exception as e:
            print(f'❌ Supabase error: {e}')
            import traceback
            traceback.print_exc()
    else:
        print('❌ Supabase not configured properly')

if __name__ == '__main__':
    test_supabase_connection()
