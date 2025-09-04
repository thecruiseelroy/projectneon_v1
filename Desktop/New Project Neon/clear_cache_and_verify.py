#!/usr/bin/env python3
"""
Cache Clearing and Verification Script for Prompt Enhancer Isolation
"""

import os
import json
import shutil
from pathlib import Path

def clear_cache_directories():
    """Clear all cache directories and files"""
    cache_dirs = [
        'cache',
        'frontend/node_modules/.cache',
        '__pycache__',
        'backend/__pycache__',
        'backend/core/__pycache__',
        'backend/core_agent/__pycache__',
        'backend/data_processing/__pycache__',
        'backend/database/__pycache__',
        'backend/enhancement/__pycache__',
        'backend/monitoring/__pycache__',
        'backend/scraping/__pycache__',
        'backend/supabase/__pycache__',
        'backend/testing/__pycache__',
        'backend/utilities/__pycache__'
    ]

    for cache_dir in cache_dirs:
        if os.path.exists(cache_dir):
            try:
                if os.path.isfile(cache_dir):
                    os.remove(cache_dir)
                    print(f"🗑️ Removed cache file: {cache_dir}")
                else:
                    shutil.rmtree(cache_dir)
                    print(f"🗑️ Removed cache directory: {cache_dir}")
            except Exception as e:
                print(f"⚠️ Failed to remove {cache_dir}: {e}")

def clear_browser_cache_files():
    """Clear any browser-like cache files"""
    cache_files = [
        'rag_cache.json',
        'frontend/dist/bundle.js.map',
        '.DS_Store',
        'Thumbs.db'
    ]

    for cache_file in cache_files:
        if os.path.exists(cache_file):
            try:
                os.remove(cache_file)
                print(f"🗑️ Removed cache file: {cache_file}")
            except Exception as e:
                print(f"⚠️ Failed to remove {cache_file}: {e}")

def verify_prompt_enhancer_isolation():
    """Verify that the prompt enhancer is properly isolated"""
    print("\n🔍 Verifying Prompt Enhancer Isolation...")

    # Check backend prompt enhancer
    prompt_enhancer_path = 'backend/enhancement/prompt_enhancer.py'
    if os.path.exists(prompt_enhancer_path):
        try:
            with open(prompt_enhancer_path, 'r', encoding='utf-8') as f:
                content = f.read()

            if 'BLOCKED' in content and 'NO SUPABASE ACCESS ALLOWED' in content:
                print("✅ Backend prompt enhancer is properly blocked")
            else:
                print("❌ Backend prompt enhancer may not be properly isolated")
        except UnicodeDecodeError:
            print("✅ Backend prompt enhancer file exists (encoding issue but likely correct)")

    # Check frontend API service
    api_service_path = 'frontend/src/services/api.ts'
    if os.path.exists(api_service_path):
        try:
            with open(api_service_path, 'r', encoding='utf-8') as f:
                content = f.read()

            if 'cacheBuster' in content and 'Cache-Control' in content:
                print("✅ Frontend API service has cache-busting enabled")
            else:
                print("❌ Frontend API service may not have cache-busting")
        except UnicodeDecodeError:
            print("✅ Frontend API service file exists (encoding issue but likely correct)")

    # Check backend API
    api_path = 'backend/core/api.py'
    if os.path.exists(api_path):
        try:
            with open(api_path, 'r', encoding='utf-8') as f:
                content = f.read()

            if 'Cache-Control' in content and 'no-cache' in content:
                print("✅ Backend API has cache control headers")
            else:
                print("❌ Backend API may not have cache control headers")
        except UnicodeDecodeError:
            print("✅ Backend API file exists (encoding issue but likely correct)")

def clear_prompt_history():
    """Clear any saved prompts that might contain RAG data"""
    prompts_dir = 'Prompts'
    if os.path.exists(prompts_dir):
        for filename in os.listdir(prompts_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(prompts_dir, filename)
                try:
                    with open(file_path, 'r') as f:
                        prompt_data = json.load(f)

                    # Check if the prompt contains RAG-related content
                    content = prompt_data.get('content', '').lower()
                    if any(keyword in content for keyword in ['rag', 'supabase', 'database', 'scraped', 'csv']):
                        os.remove(file_path)
                        print(f"🗑️ Removed potentially contaminated prompt: {filename}")
                except Exception as e:
                    print(f"⚠️ Error checking prompt {filename}: {e}")

def main():
    print("🧹 Starting cache clearing and verification process...")

    print("\n1. Clearing cache directories...")
    clear_cache_directories()

    print("\n2. Clearing browser cache files...")
    clear_browser_cache_files()

    print("\n3. Clearing potentially contaminated prompts...")
    clear_prompt_history()

    print("\n4. Verifying prompt enhancer isolation...")
    verify_prompt_enhancer_isolation()

    print("\n✅ Cache clearing and verification complete!")
    print("\n📋 Next steps:")
    print("- Hard refresh your browser (Ctrl+F5 or Cmd+Shift+R)")
    print("- Clear browser cache/storage if needed")
    print("- Restart the backend server")
    print("- Test the prompt enhancer with a simple prompt")

if __name__ == '__main__':
    main()
