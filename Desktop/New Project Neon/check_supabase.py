#!/usr/bin/env python3
import sys
import os
sys.path.append('backend')

from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
import json

# Load config
with open('config.json', 'r') as f:
    config = json.load(f)

print("Initializing Supabase handler...")

# Initialize handler
handler = SupabaseMemoryHandler(
    config['supabase']['url'],
    config['supabase']['service_role_key']
)

print("Checking domains...")

# Check domains
domains = handler.get_all_domains()
print(f'Found domains: {domains}')

# Check total records
if domains:
    for domain in domains:
        stats = handler.get_domain_stats(domain)
        print(f'Domain {domain}: {stats}')
else:
    print('No domains found in Supabase')

# Also check total record count
try:
    result = handler.supabase.table('scraped_content').select('id', count='exact').execute()
    total_records = result.count if hasattr(result, 'count') else len(result.data) if result.data else 0
    print(f'Total records in scraped_content table: {total_records}')
except Exception as e:
    print(f'Error getting total record count: {e}')
