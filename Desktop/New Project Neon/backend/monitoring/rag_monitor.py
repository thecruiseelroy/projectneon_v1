"""
RAG Context Monitor - Automatically updates RAG context when memory files change
"""
import os
import time
import hashlib
import threading
from typing import Dict, Set, Optional
from pathlib import Path
import json


class RAGMonitor:
    """Monitors memory directory for changes and maintains cached RAG context"""

    def __init__(self, memory_dir: str = 'memory', cache_file: str = 'rag_cache.json'):
        self.memory_dir = Path(memory_dir)
        self.cache_file = Path(cache_file)
        self.file_hashes: Dict[str, str] = {}
        self.cached_context: str = ""
        self.last_update_time: float = 0
        self.monitoring_active: bool = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()

        # Ensure memory directory exists
        self.memory_dir.mkdir(exist_ok=True)

        # Load existing cache if available
        self._load_cache()

        # Initial scan and cache update
        self._update_cache()

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate MD5 hash of a file"""
        try:
            with open(file_path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception as e:
            print(f"Error calculating hash for {file_path}: {e}")
            return ""

    def _get_file_info(self, file_path: Path) -> Dict:
        """Get file information including hash and modification time"""
        return {
            'path': str(file_path),
            'hash': self._calculate_file_hash(file_path),
            'mtime': file_path.stat().st_mtime,
            'size': file_path.stat().st_size
        }

    def _scan_memory_files(self) -> Dict[str, Dict]:
        """Scan all memory files and return their info"""
        memory_files = {}

        if not self.memory_dir.exists():
            return memory_files

        for file_path in self.memory_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in ['.txt', '.md', '.csv']:
                memory_files[str(file_path)] = self._get_file_info(file_path)

        return memory_files

    def _load_file_content(self, file_path) -> str:
        """Load content from a memory file"""
        try:
            # Handle both Path and string inputs
            if isinstance(file_path, str):
                file_path = Path(file_path)
                file_name = file_path.name
            else:
                file_name = file_path.name

            # Special handling for CSV files
            if file_path.suffix.lower() == '.csv':
                return self._load_csv_content(file_path, file_name)
            else:
                # Try different encodings for text files
                encodings_to_try = ['utf-8', 'utf-16', 'utf-8-sig', 'cp1252', 'latin1']
                content = None

                for encoding in encodings_to_try:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                            break
                    except (UnicodeDecodeError, UnicodeError):
                        continue
                    except Exception as e:
                        print(f"Error with {encoding} encoding for {file_path}: {e}")
                        continue

                if content is None:
                    # Binary fallback for text files
                    try:
                        with open(file_path, 'rb') as f:
                            raw_content = f.read()
                            # Try to decode, removing BOM if present
                            if raw_content.startswith(b'\xff\xfe'):  # UTF-16 LE BOM
                                content = raw_content.decode('utf-16')
                            elif raw_content.startswith(b'\xfe\xff'):  # UTF-16 BE BOM
                                content = raw_content.decode('utf-16')
                            elif raw_content.startswith(b'\xef\xbb\xbf'):  # UTF-8 BOM
                                content = raw_content[3:].decode('utf-8')
                            else:
                                # Try UTF-8 without BOM
                                content = raw_content.decode('utf-8')
                    except Exception as e:
                        print(f"Binary fallback failed for {file_path}: {e}")
                        # Final fallback with error replacement
                        try:
                            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                                content = f.read()
                        except Exception as final_e:
                            print(f"Final fallback failed for {file_path}: {final_e}")
                            return f"\n--- Error reading {file_name} ---\n"

                return f"\n--- Content from {file_name} ---\n{content}\n\n"
        except Exception as e:
            file_name = file_path.name if hasattr(file_path, 'name') else str(file_path)
            print(f"Error reading {file_path}: {e}")
            return f"\n--- Error reading {file_name} ---\nError: {str(e)}\n\n"

    def _load_csv_content(self, file_path, file_name) -> str:
        """Load and format CSV content for RAG"""
        try:
            import csv
            content_parts = []

            # Try different encodings to handle various CSV files
            encodings_to_try = ['utf-8', 'utf-16', 'utf-8-sig', 'cp1252', 'latin1']

            reader = None
            for encoding in encodings_to_try:
                try:
                    with open(file_path, 'r', encoding=encoding) as f:
                        # Skip BOM if present (for UTF-16 files)
                        if encoding == 'utf-16':
                            f.read(1)  # Skip BOM
                        reader = csv.DictReader(f)
                        break
                except (UnicodeDecodeError, UnicodeError):
                    continue
                except Exception as e:
                    print(f"Error with {encoding} encoding for {file_path}: {e}")
                    continue

            if reader is None:
                # If all encodings fail, try binary mode and decode manually
                try:
                    with open(file_path, 'rb') as f:
                        raw_content = f.read()
                        # Try to decode, removing BOM if present
                        if raw_content.startswith(b'\xff\xfe'):  # UTF-16 LE BOM
                            content = raw_content.decode('utf-16')
                        elif raw_content.startswith(b'\xfe\xff'):  # UTF-16 BE BOM
                            content = raw_content.decode('utf-16')
                        elif raw_content.startswith(b'\xef\xbb\xbf'):  # UTF-8 BOM
                            content = raw_content[3:].decode('utf-8')
                        else:
                            # Try UTF-8 without BOM
                            content = raw_content.decode('utf-8')

                        # Parse as CSV from string
                        import io
                        reader = csv.DictReader(io.StringIO(content))
                except Exception as e:
                    print(f"Error parsing CSV {file_path} with binary fallback: {e}")
                    # Final fallback - treat as plain text
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                            content = f.read()
                            return f"\n--- Content from {file_name} (CSV as text) ---\n{content}\n\n"
                    except Exception as final_e:
                        print(f"Final fallback failed for {file_path}: {final_e}")
                        return f"\n--- Error reading {file_name} ---\n"

            # Process the CSV data
            for row_num, row in enumerate(reader, 1):
                # Format each row as structured content
                row_content = f"\n--- Row {row_num} from {file_name} ---\n"
                for key, value in row.items():
                    if value and value.strip():  # Only include non-empty values
                        # Clean the value and key
                        clean_key = str(key).strip() if key else ""
                        clean_value = str(value).strip() if value else ""
                        if clean_key and clean_value:
                            row_content += f"{clean_key}: {clean_value}\n"
                content_parts.append(row_content)

            if content_parts:
                return "".join(content_parts)
            else:
                return f"\n--- {file_name} (empty or no valid data) ---\n"

        except Exception as e:
            print(f"Error parsing CSV {file_path}: {e}")
            # Fallback to regular file reading with error handling
            try:
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                    return f"\n--- Content from {file_name} (CSV as text) ---\n{content}\n\n"
            except Exception as fallback_e:
                print(f"Fallback failed for {file_path}: {fallback_e}")
                return f"\n--- Error reading {file_name} ---\n"

    def _update_cache(self):
        """Update the cached RAG context if files have changed"""
        with self.lock:
            current_files = self._scan_memory_files()
            current_hashes = {path: info['hash'] for path, info in current_files.items()}

            # Check if any files have changed
            if current_hashes != self.file_hashes:
                print("🔄 RAG context update detected, refreshing cache...")

                # Build new context
                new_context = ""
                for file_path_str, file_info in current_files.items():
                    file_path = Path(file_path_str)
                    new_context += self._load_file_content(file_path)

                # Update cache
                self.cached_context = new_context
                self.file_hashes = current_hashes
                self.last_update_time = time.time()

                # Save cache to file
                self._save_cache()

                print(f"✅ RAG cache updated with {len(current_files)} files at {time.strftime('%H:%M:%S')}")

    def _save_cache(self):
        """Save cache to file"""
        try:
            cache_data = {
                'file_hashes': self.file_hashes,
                'last_update_time': self.last_update_time,
                'context_length': len(self.cached_context)
            }

            # Don't save the actual context to file (too large)
            # Just save metadata for cache validation
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, indent=2)

        except Exception as e:
            print(f"Error saving cache: {e}")

    def _load_cache(self):
        """Load cache metadata from file"""
        try:
            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                    self.file_hashes = cache_data.get('file_hashes', {})
                    self.last_update_time = cache_data.get('last_update_time', 0)
                    print(f"📂 Loaded RAG cache metadata from {self.cache_file}")

                    # If we have cached file info but no context, rebuild it
                    if self.file_hashes and not self.cached_context:
                        print("🔄 Rebuilding RAG context from cached file information...")
                        self._rebuild_context_from_cache()
        except Exception as e:
            print(f"Error loading cache: {e}")

    def _rebuild_context_from_cache(self):
        """Rebuild context from cached file information"""
        try:
            context_parts = []
            for file_path_str in self.file_hashes.keys():
                file_path = Path(file_path_str)
                if file_path.exists():
                    context_parts.append(self._load_file_content(file_path))

            if context_parts:
                self.cached_context = "".join(context_parts)
                print(f"✅ Rebuilt RAG context with {len(self.cached_context)} characters from {len(context_parts)} files")
        except Exception as e:
            print(f"Error rebuilding context from cache: {e}")
            # Force a fresh update if rebuild fails
            self._update_cache()

    def get_rag_context(self, force_refresh: bool = False) -> str:
        """Get the current RAG context, optionally forcing a refresh"""
        if force_refresh:
            self._update_cache()

        return self.cached_context

    def get_cache_status(self) -> Dict:
        """Get status information about the cache"""
        with self.lock:
            current_files = self._scan_memory_files()
            return {
                'cached_files': len(self.file_hashes),
                'current_files': len(current_files),
                'last_update': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.last_update_time)),
                'context_length': len(self.cached_context),
                'cache_file_exists': self.cache_file.exists(),
                'monitoring_active': self.monitoring_active
            }

    def start_monitoring(self, check_interval: float = 5.0):
        """Start background monitoring for file changes"""
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(check_interval,),
            daemon=True
        )
        self.monitor_thread.start()
        print(f"👀 Started RAG monitoring (check every {check_interval}s)")

    def stop_monitoring(self):
        """Stop background monitoring"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        print("⏹️ Stopped RAG monitoring")

    def _monitor_loop(self, check_interval: float):
        """Background monitoring loop"""
        while self.monitoring_active:
            try:
                self._update_cache()
                time.sleep(check_interval)
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                time.sleep(check_interval)

    def force_refresh(self):
        """Force a cache refresh"""
        print("🔄 Forcing RAG cache refresh...")
        self._update_cache()
        return self.get_cache_status()


# Global RAG monitor instance
_rag_monitor: Optional[RAGMonitor] = None


def get_rag_monitor() -> RAGMonitor:
    """Get the global RAG monitor instance"""
    global _rag_monitor
    if _rag_monitor is None:
        _rag_monitor = RAGMonitor()
    return _rag_monitor


def initialize_rag_monitoring():
    """Initialize and start RAG monitoring"""
    monitor = get_rag_monitor()
    monitor.start_monitoring()
    return monitor


if __name__ == "__main__":
    # Test the monitor
    monitor = initialize_rag_monitoring()

    try:
        while True:
            status = monitor.get_cache_status()
            print(f"Cache status: {status}")
            time.sleep(10)
    except KeyboardInterrupt:
        monitor.stop_monitoring()
