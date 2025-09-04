"""
Supabase-based RAG Context Monitor - Automatically updates RAG context from Supabase database
"""
import time
import threading
from typing import Dict, Optional, List
import json
from pathlib import Path
from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler


class SupabaseRAGMonitor:
    """Monitors Supabase database for changes and maintains cached RAG context"""

    def __init__(self, supabase_handler: SupabaseMemoryHandler, cache_file: str = 'rag_cache.json', max_context_length: int = 100000):
        self.supabase_handler = supabase_handler
        self.cache_file = Path(cache_file)
        self.cached_context: str = ""
        self.last_update_time: float = 0
        self.last_record_count: int = 0
        self.monitoring_active: bool = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()
        self.max_context_length = max_context_length  # Maximum context length in characters

        # Load existing cache if available
        self._load_cache()

        # Initial scan and cache update
        self._update_cache()

    def _load_cache(self):
        """Load cache metadata and context from file"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    self.last_update_time = cache_data.get('last_update_time', 0)
                    self.last_record_count = cache_data.get('record_count', 0)
                    # Load the actual cached context if it exists
                    if 'cached_context' in cache_data:
                        self.cached_context = cache_data['cached_context']
                        print("📂 Loaded Supabase RAG cache metadata and context")
                    else:
                        print("📂 Loaded Supabase RAG cache metadata (context needs rebuild)")
                        # Rebuild context if metadata exists but context doesn't
                        self._rebuild_context_from_cache()
        except Exception as e:
            print(f"Error loading Supabase cache: {e}")

    def _save_cache(self):
        """Save cache metadata and context to file"""
        try:
            cache_data = {
                'last_update_time': self.last_update_time,
                'record_count': self.last_record_count,
                'context_length': len(self.cached_context),
                'cache_type': 'supabase',
                'cached_context': self.cached_context  # Save the actual context
            }

            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2)

        except Exception as e:
            print(f"Error saving Supabase cache: {e}")

    def _rebuild_context_from_cache(self):
        """Rebuild context from database when cache metadata exists but context is missing"""
        try:
            print("🔄 Rebuilding RAG context from database...")
            # Force a fresh update from database
            self.cached_context = self.supabase_handler.get_all_data_for_rag()
            print(f"✅ Rebuilt context with {len(self.cached_context)} characters")
        except Exception as e:
            print(f"Error rebuilding context from cache: {e}")
            self.cached_context = ""

    def _update_cache(self):
        """Update the cached RAG context from Supabase with smart length management"""
        with self.lock:
            try:
                # Get current record count to check for changes
                current_count = self.supabase_handler.get_data_count()

                # Check if data has changed
                if current_count != self.last_record_count:
                    print(f"🔄 Supabase data changed ({current_count} records), refreshing RAG cache...")

                    # Build new context from all Supabase data
                    full_context = self.supabase_handler.get_all_data_for_rag()

                    # Smart context management for large datasets
                    if len(full_context) > self.max_context_length:
                        print(f"📏 Context too large ({len(full_context)} chars), applying smart truncation to {self.max_context_length} chars...")
                        new_context = self._truncate_context_smartly(full_context, self.max_context_length)
                        print(f"✂️ Truncated to {len(new_context)} characters while preserving {len(new_context.split('--- Content from'))-1} most recent entries")
                    else:
                        new_context = full_context
                        print(f"✅ Context fits within limit: {len(new_context)} characters")

                    # Update cache
                    self.cached_context = new_context
                    self.last_record_count = current_count
                    self.last_update_time = time.time()

                    # Save cache metadata
                    self._save_cache()

                    print(f"✅ Supabase RAG cache updated with {current_count} records at {time.strftime('%H:%M:%S')}")
                else:
                    print(f"📊 Supabase data unchanged ({current_count} records)")

            except Exception as e:
                print(f"Error updating Supabase RAG cache: {e}")

    def _truncate_context_smartly(self, full_context: str, max_length: int) -> str:
        """Smart truncation that preserves most recent and complete entries"""
        try:
            # Split by content sections
            sections = full_context.split('\n--- Content from')

            # Keep the header if it exists
            result_parts = []
            current_length = 0

            # Start with sections (skip empty first element if split created one)
            for i, section in enumerate(sections):
                if i == 0 and not section.strip():
                    continue  # Skip empty first section

                # Add back the separator for non-first sections
                if i > 0:
                    section = '\n--- Content from' + section

                section_length = len(section)

                # If adding this section would exceed limit, stop
                if current_length + section_length > max_length:
                    remaining_space = max_length - current_length
                    if remaining_space > 100:  # Only add if we have reasonable space
                        # Truncate this section to fit
                        truncated_section = section[:remaining_space-3] + "..."
                        result_parts.append(truncated_section)
                    break

                result_parts.append(section)
                current_length += section_length

            return ''.join(result_parts)

        except Exception as e:
            print(f"Error in smart truncation: {e}")
            # Fallback to simple truncation
            return full_context[:max_length-3] + "..."

    def get_rag_context(self, force_refresh: bool = False) -> str:
        """Get the current RAG context, optionally forcing a refresh"""
        if force_refresh:
            self._update_cache()

        return self.cached_context

    def get_cache_status(self) -> Dict:
        """Get status information about the Supabase cache"""
        with self.lock:
            current_count = self.supabase_handler.get_data_count()
            domain_count = self.supabase_handler.get_domain_count()

            return {
                'total_records': current_count,
                'cached_records': self.last_record_count,
                'total_domains': domain_count,
                'last_update': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.last_update_time)),
                'context_length': len(self.cached_context),
                'max_context_length': self.max_context_length,
                'context_utilization': len(self.cached_context) / self.max_context_length * 100,
                'cache_file_exists': self.cache_file.exists(),
                'monitoring_active': self.monitoring_active,
                'storage_type': 'supabase'
            }

    def get_context_stats(self) -> Dict:
        """Get detailed statistics about the current RAG context"""
        if not self.cached_context:
            return {'error': 'No context available'}

        sections = self.cached_context.split('\n--- Content from')
        sections = [s for s in sections if s.strip()]  # Remove empty sections

        stats = {
            'total_characters': len(self.cached_context),
            'total_sections': len(sections),
            'max_context_length': self.max_context_length,
            'utilization_percentage': len(self.cached_context) / self.max_context_length * 100,
            'average_section_length': len(self.cached_context) / len(sections) if sections else 0,
            'sections': []
        }

        for i, section in enumerate(sections):
            section_lines = section.split('\n')
            title_line = next((line for line in section_lines if line.startswith('Title:')), 'No title')
            url_line = next((line for line in section_lines if line.startswith('URL:')), 'No URL')

            stats['sections'].append({
                'index': i,
                'title': title_line.replace('Title: ', '') if title_line != 'No title' else 'Unknown',
                'url': url_line.replace('URL: ', '') if url_line != 'No URL' else 'Unknown',
                'length': len(section)
            })

        return stats

    def start_monitoring(self, check_interval: float = 30.0):
        """Start background monitoring for database changes"""
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(check_interval,),
            daemon=True
        )
        self.monitor_thread.start()
        print(f"👀 Started Supabase RAG monitoring (check every {check_interval}s)")

    def stop_monitoring(self):
        """Stop background monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        print("⏹️ Stopped Supabase RAG monitoring")

    def _monitor_loop(self, check_interval: float):
        """Background monitoring loop"""
        while self.monitoring_active:
            try:
                self._update_cache()
                time.sleep(check_interval)
            except Exception as e:
                print(f"Error in Supabase monitoring loop: {e}")
                time.sleep(check_interval)

    def force_refresh(self):
        """Force a cache refresh"""
        print("🔄 Forcing Supabase RAG cache refresh...")
        self._update_cache()
        return self.get_cache_status()

    def get_domain_context(self, domain: str) -> str:
        """Get RAG context for a specific domain"""
        return self.supabase_handler.get_domain_data_for_rag(domain)

    def search_context(self, query: str, limit: int = 50) -> List[Dict]:
        """Search the database content"""
        return self.supabase_handler.search_content(query, limit)


# Global Supabase RAG monitor instance
_supabase_rag_monitor: Optional[SupabaseRAGMonitor] = None


def get_supabase_rag_monitor(supabase_handler: Optional[SupabaseMemoryHandler] = None, max_context_length: int = 100000) -> SupabaseRAGMonitor:
    """Get the global Supabase RAG monitor instance"""
    global _supabase_rag_monitor
    if _supabase_rag_monitor is None and supabase_handler:
        _supabase_rag_monitor = SupabaseRAGMonitor(supabase_handler, max_context_length=max_context_length)
    return _supabase_rag_monitor


def initialize_supabase_rag_monitoring(supabase_handler: SupabaseMemoryHandler, max_context_length: int = 100000):
    """Initialize and start Supabase RAG monitoring"""
    monitor = get_supabase_rag_monitor(supabase_handler, max_context_length)
    monitor.start_monitoring()
    return monitor


if __name__ == "__main__":
    # Test the Supabase monitor (requires proper Supabase setup)
    print("This module requires a properly configured SupabaseMemoryHandler to run tests.")
