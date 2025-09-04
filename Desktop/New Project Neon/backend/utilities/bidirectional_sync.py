"""
Bidirectional sync system for Supabase and local cache.
Ensures data consistency between Supabase (primary) and local cache (secondary).
"""
import json
import os
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import hashlib

from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler


class BidirectionalSync:
    """Handles bidirectional synchronization between Supabase and local cache."""

    def __init__(self, supabase_handler: SupabaseMemoryHandler, cache_dir: str = 'cache'):
        self.supabase_handler = supabase_handler
        self.cache_dir = cache_dir
        self.sync_metadata_file = os.path.join(cache_dir, 'sync_metadata.json')
        self.data_cache_file = os.path.join(cache_dir, 'data_cache.json')

        # Create cache directory if it doesn't exist
        os.makedirs(cache_dir, exist_ok=True)

        # Initialize sync metadata
        self._load_sync_metadata()

    def _load_sync_metadata(self):
        """Load sync metadata from cache"""
        if os.path.exists(self.sync_metadata_file):
            try:
                with open(self.sync_metadata_file, 'r') as f:
                    self.sync_metadata = json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load sync metadata: {e}")
                self.sync_metadata = self._get_default_sync_metadata()
        else:
            self.sync_metadata = self._get_default_sync_metadata()

    def _get_default_sync_metadata(self) -> Dict[str, Any]:
        """Get default sync metadata"""
        return {
            'last_supabase_sync': None,
            'last_cache_sync': None,
            'supabase_record_count': 0,
            'cache_record_count': 0,
            'sync_version': '1.0'
        }

    def _save_sync_metadata(self):
        """Save sync metadata to cache"""
        try:
            with open(self.sync_metadata_file, 'w') as f:
                json.dump(self.sync_metadata, f, indent=2, default=str)
        except Exception as e:
            print(f"Warning: Failed to save sync metadata: {e}")

    def _calculate_record_hash(self, record: Dict) -> str:
        """Calculate hash for a record to detect changes"""
        # Create a stable string representation for hashing
        hash_data = {
            'url': record.get('url', ''),
            'title': record.get('title', ''),
            'content': record.get('content', ''),
            'meta': record.get('meta', ''),
            'status': record.get('status', '')
        }
        hash_string = json.dumps(hash_data, sort_keys=True)
        return hashlib.md5(hash_string.encode()).hexdigest()

    def sync_from_supabase_to_cache(self, force: bool = False) -> Dict[str, Any]:
        """Sync data from Supabase to local cache"""
        try:
            print("🔄 Syncing from Supabase to local cache...")

            # Get recent data from Supabase
            supabase_data = self.supabase_handler.get_recent_data(limit=1000)
            supabase_count = len(supabase_data)

            if supabase_count == 0:
                return {
                    'success': True,
                    'message': 'No data in Supabase to sync',
                    'synced_records': 0,
                    'skipped_records': 0
                }

            # Load existing cache data
            cache_data = self._load_cache_data()
            cache_count = len(cache_data)

            # Create lookup dict for faster comparison
            cache_lookup = {record['url']: record for record in cache_data}

            synced_records = 0
            skipped_records = 0

            for supabase_record in supabase_data:
                url = supabase_record.get('url', '')
                if not url:
                    continue

                # Check if record exists in cache
                if url in cache_lookup:
                    # Compare hashes to see if update is needed
                    cache_record = cache_lookup[url]
                    supabase_hash = self._calculate_record_hash(supabase_record)
                    cache_hash = self._calculate_record_hash(cache_record)

                    if supabase_hash != cache_hash:
                        # Update existing record
                        cache_record.update({
                            'title': supabase_record.get('title', ''),
                            'content': supabase_record.get('content', ''),
                            'meta': supabase_record.get('meta', ''),
                            'schema': supabase_record.get('schema', '{}'),
                            'status': supabase_record.get('status', ''),
                            'domain': supabase_record.get('domain', ''),
                            'last_synced': datetime.now().isoformat(),
                            'sync_hash': supabase_hash
                        })
                        synced_records += 1
                        print(f"   ✅ Updated cache record: {url[:50]}...")
                    else:
                        skipped_records += 1
                else:
                    # Add new record
                    cache_record = {
                        'url': url,
                        'title': supabase_record.get('title', ''),
                        'content': supabase_record.get('content', ''),
                        'meta': supabase_record.get('meta', ''),
                        'schema': supabase_record.get('schema', '{}'),
                        'status': supabase_record.get('status', ''),
                        'domain': supabase_record.get('domain', ''),
                        'created_at': supabase_record.get('created_at', datetime.now().isoformat()),
                        'last_synced': datetime.now().isoformat(),
                        'sync_hash': self._calculate_record_hash(supabase_record)
                    }
                    cache_data.append(cache_record)
                    synced_records += 1
                    print(f"   ✅ Added new cache record: {url[:50]}...")

            # Save updated cache
            self._save_cache_data(cache_data)

            # Update sync metadata
            self.sync_metadata['last_supabase_sync'] = datetime.now().isoformat()
            self.sync_metadata['supabase_record_count'] = supabase_count
            self.sync_metadata['cache_record_count'] = len(cache_data)
            self._save_sync_metadata()

            return {
                'success': True,
                'message': f'Synced {synced_records} records from Supabase to cache, skipped {skipped_records}',
                'synced_records': synced_records,
                'skipped_records': skipped_records,
                'total_supabase_records': supabase_count,
                'total_cache_records': len(cache_data)
            }

        except Exception as e:
            print(f"❌ Error syncing from Supabase to cache: {e}")
            return {
                'success': False,
                'message': f'Failed to sync from Supabase to cache: {e}',
                'synced_records': 0,
                'skipped_records': 0
            }

    def sync_from_cache_to_supabase(self, force: bool = False) -> Dict[str, Any]:
        """Sync data from local cache to Supabase"""
        try:
            print("🔄 Syncing from local cache to Supabase...")

            # Load cache data
            cache_data = self._load_cache_data()
            cache_count = len(cache_data)

            if cache_count == 0:
                return {
                    'success': True,
                    'message': 'No data in cache to sync',
                    'synced_records': 0,
                    'skipped_records': 0
                }

            synced_records = 0
            skipped_records = 0

            for cache_record in cache_data:
                url = cache_record.get('url', '')
                if not url:
                    continue

                # Check if record exists in Supabase
                supabase_record = self.supabase_handler.get_data_by_url(url)

                if supabase_record:
                    # Record exists, check if it needs updating
                    supabase_hash = self._calculate_record_hash(supabase_record)
                    cache_hash = cache_record.get('sync_hash', '')

                    if cache_hash and supabase_hash != cache_hash:
                        # Update Supabase record
                        update_data = {
                            'title': cache_record.get('title', ''),
                            'meta': cache_record.get('meta', ''),
                            'content': cache_record.get('content', ''),
                            'schema': cache_record.get('schema', '{}'),
                            'status': cache_record.get('status', 'scraped')
                        }

                        if self.supabase_handler.update_row_by_url(url, update_data):
                            synced_records += 1
                            print(f"   ✅ Updated Supabase record: {url[:50]}...")
                        else:
                            print(f"   ❌ Failed to update Supabase record: {url[:50]}...")
                    else:
                        skipped_records += 1
                else:
                    # Record doesn't exist in Supabase, add it
                    supabase_data = {
                        'title': cache_record.get('title', ''),
                        'url': url,
                        'meta': cache_record.get('meta', ''),
                        'content': cache_record.get('content', ''),
                        'schema': cache_record.get('schema', '{}'),
                        'status': cache_record.get('status', 'scraped')
                    }

                    domain = cache_record.get('domain', '')
                    if not domain:
                        from backend.data_processing.url_utils import URLUtils
                        domain = URLUtils.extract_domain(url)

                    if self.supabase_handler.save_data(supabase_data, domain):
                        synced_records += 1
                        print(f"   ✅ Added new Supabase record: {url[:50]}...")
                    else:
                        print(f"   ❌ Failed to add Supabase record: {url[:50]}...")

            # Update sync metadata
            self.sync_metadata['last_cache_sync'] = datetime.now().isoformat()
            self.sync_metadata['cache_record_count'] = cache_count
            supabase_total = self.supabase_handler.get_data_count()
            self.sync_metadata['supabase_record_count'] = supabase_total
            self._save_sync_metadata()

            return {
                'success': True,
                'message': f'Synced {synced_records} records from cache to Supabase, skipped {skipped_records}',
                'synced_records': synced_records,
                'skipped_records': skipped_records,
                'total_cache_records': cache_count,
                'total_supabase_records': supabase_total
            }

        except Exception as e:
            print(f"❌ Error syncing from cache to Supabase: {e}")
            return {
                'success': False,
                'message': f'Failed to sync from cache to Supabase: {e}',
                'synced_records': 0,
                'skipped_records': 0
            }

    def bidirectional_sync(self, force: bool = False) -> Dict[str, Any]:
        """Perform bidirectional sync between Supabase and cache"""
        print("🔄 Starting bidirectional sync...")

        # First sync from Supabase to cache
        supabase_to_cache_result = self.sync_from_supabase_to_cache(force)

        # Then sync from cache to Supabase
        cache_to_supabase_result = self.sync_from_cache_to_supabase(force)

        # Combine results
        total_synced = (supabase_to_cache_result.get('synced_records', 0) +
                       cache_to_supabase_result.get('synced_records', 0))
        total_skipped = (supabase_to_cache_result.get('skipped_records', 0) +
                        cache_to_supabase_result.get('skipped_records', 0))

        success = supabase_to_cache_result.get('success', False) and cache_to_supabase_result.get('success', False)

        result = {
            'success': success,
            'total_synced': total_synced,
            'total_skipped': total_skipped,
            'supabase_to_cache': supabase_to_cache_result,
            'cache_to_supabase': cache_to_supabase_result
        }

        if success:
            result['message'] = f'Bidirectional sync completed: {total_synced} records synced, {total_skipped} skipped'
            print(f"✅ {result['message']}")
        else:
            result['message'] = 'Bidirectional sync completed with errors'
            print(f"⚠️ {result['message']}")

        return result

    def _load_cache_data(self) -> List[Dict]:
        """Load data from local cache"""
        if os.path.exists(self.data_cache_file):
            try:
                with open(self.data_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load cache data: {e}")
                return []
        return []

    def _save_cache_data(self, data: List[Dict]):
        """Save data to local cache"""
        try:
            with open(self.data_cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Warning: Failed to save cache data: {e}")

    def get_sync_status(self) -> Dict[str, Any]:
        """Get current sync status"""
        try:
            cache_data = self._load_cache_data()
            supabase_count = self.supabase_handler.get_data_count()

            return {
                'sync_metadata': self.sync_metadata,
                'cache_records': len(cache_data),
                'supabase_records': supabase_count,
                'last_supabase_sync': self.sync_metadata.get('last_supabase_sync'),
                'last_cache_sync': self.sync_metadata.get('last_cache_sync'),
                'needs_sync': self._check_if_sync_needed()
            }
        except Exception as e:
            return {
                'error': f'Failed to get sync status: {e}',
                'cache_records': 0,
                'supabase_records': 0
            }

    def _check_if_sync_needed(self) -> bool:
        """Check if sync is needed based on record counts and timestamps"""
        try:
            cache_data = self._load_cache_data()
            supabase_count = self.supabase_handler.get_data_count()

            # Check if counts differ
            if len(cache_data) != supabase_count:
                return True

            # Check if last sync is older than 1 hour
            last_sync = self.sync_metadata.get('last_supabase_sync')
            if last_sync:
                last_sync_time = datetime.fromisoformat(last_sync)
                if datetime.now() - last_sync_time > timedelta(hours=1):
                    return True

            return False
        except Exception:
            return True  # If we can't check, assume sync is needed

    def clear_cache(self) -> bool:
        """Clear local cache"""
        try:
            if os.path.exists(self.data_cache_file):
                os.remove(self.data_cache_file)
            if os.path.exists(self.sync_metadata_file):
                os.remove(self.sync_metadata_file)

            # Reset metadata
            self.sync_metadata = self._get_default_sync_metadata()
            self._save_sync_metadata()

            print("🗑️ Local cache cleared")
            return True
        except Exception as e:
            print(f"❌ Failed to clear cache: {e}")
            return False
