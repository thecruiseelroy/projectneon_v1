"""CSV file operations for web scraper data storage."""
import csv
import os
from typing import Dict, Optional


class CSVHandler:
    """Handles CSV file operations for scraped data."""

    def __init__(self, memory_dir: str = 'memory'):
        self.memory_dir = memory_dir
        os.makedirs(memory_dir, exist_ok=True)

    def _ensure_directory(self, csv_path: str) -> str:
        """Ensure the directory exists and return absolute path"""
        if not os.path.isabs(csv_path):
            csv_path = os.path.join(os.getcwd(), csv_path)

        directory = os.path.dirname(csv_path)
        os.makedirs(directory, exist_ok=True)
        return csv_path

    def _check_file_status(self, csv_path: str) -> tuple[bool, bool]:
        """Check if file exists and has content. Returns (exists, has_content)"""
        if not os.path.exists(csv_path):
            return False, False

        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                file_has_content = len(content) > 0
                # Check if header exists
                has_header = 'title,url,meta,content,schema' in content
                return True, file_has_content and has_header
        except Exception:
            # If we can't read the file, assume it has content to avoid overwriting
            return True, True

    def save_data(self, data: Dict, csv_path: Optional[str] = None) -> bool:
        """Save scraped data to CSV file"""
        try:
            # Generate domain-based filename if no path provided
            if csv_path is None:
                from backend.data_processing.url_utils import URLUtils
                domain = URLUtils.extract_domain(data['url'])
                csv_path = f'{self.memory_dir}/{domain}.csv'

            csv_path = self._ensure_directory(csv_path)

            # Prepare row data
            row = {
                'title': data['title'],
                'url': data['url'],
                'meta': data['meta'],
                'content': data['content'],
                'schema': data['schema']
            }

            file_exists, has_valid_header = self._check_file_status(csv_path)

            # Use append mode to add rows instead of overwriting
            with open(csv_path, 'a', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['title', 'url', 'meta', 'content', 'schema']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                # Write header only if file doesn't exist or doesn't have valid header
                if not file_exists or not has_valid_header:
                    writer.writeheader()
                    print(f"   📝 Writing header to CSV file: {csv_path}")

                writer.writerow(row)
                print(f"   ✅ Successfully saved data to CSV file: {data['title'][:50]}...")
                print(f"   📊 Row data: title='{row['title'][:30]}...', url='{row['url'][:50]}...'")

            return True

        except Exception as e:
            print(f"Error saving to CSV: {e}")
            return False

    def update_row_by_url(self, csv_path: str, url: str, update_data: Dict) -> bool:
        """Update an existing row in CSV file by URL"""
        try:
            csv_path = self._ensure_directory(csv_path)

            # Read existing data
            rows = []
            file_exists, has_header = self._check_file_status(csv_path)

            if not file_exists:
                return False

            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)

            # Update the matching row
            updated = False
            for row in rows:
                if row.get('url') == url:
                    row.update(update_data)
                    updated = True
                    break

            if not updated:
                return False

            # Write back to file
            with open(csv_path, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['title', 'url', 'meta', 'content', 'schema']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)

            return True

        except Exception as e:
            print(f"Error updating CSV row: {e}")
            return False

    def get_file_info(self, csv_path: str) -> Dict[str, any]:
        """Get information about a CSV file"""
        try:
            csv_path = self._ensure_directory(csv_path)
            exists, has_header = self._check_file_status(csv_path)

            if not exists:
                return {'exists': False, 'has_header': False, 'row_count': 0}

            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                return {
                    'exists': True,
                    'has_header': has_header,
                    'row_count': len(rows)
                }
        except Exception as e:
            return {'exists': False, 'has_header': False, 'row_count': 0, 'error': str(e)}
