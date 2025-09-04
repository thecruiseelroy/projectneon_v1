import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import csv
import json
import os

from backend.data_processing.url_utils import URLUtils
from backend.data_processing.content_extractor import ContentExtractor
from backend.data_processing.csv_handler import CSVHandler
from backend.scraping.sitemap_handler import SitemapHandler

# Try to import Supabase components
try:
    from backend.supabase.supabase_memory_handler import SupabaseMemoryHandler
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    SupabaseMemoryHandler = None

class WebScraper:
    """Refactored web scraper using composition and specialized modules."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

        # Initialize specialized handlers
        self.url_utils = URLUtils()
        self.content_extractor = ContentExtractor()
        self.csv_handler = CSVHandler(memory_dir='memory')
        self.sitemap_handler = SitemapHandler(self.session)

        # Initialize Supabase handler if available and configured
        self.supabase_handler = None
        self.use_supabase = False

        if SUPABASE_AVAILABLE:
            try:
                # Try to load Supabase config
                config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
                with open(config_path, 'r') as f:
                    config = json.load(f)

                supabase_config = config.get('supabase', {})
                supabase_url = supabase_config.get('url')
                supabase_key = supabase_config.get('service_role_key')
                use_supabase = config.get('use_supabase_memory', False)

                if (use_supabase and supabase_url and supabase_key and
                    supabase_url != "YOUR_SUPABASE_URL_HERE"):
                    self.supabase_handler = SupabaseMemoryHandler(supabase_url, supabase_key)
                    self.use_supabase = True
                    print("✅ WebScraper initialized with Supabase support")
                else:
                    print("⚠️  Supabase not configured - using CSV fallback")
                    self.use_supabase = False

            except Exception as e:
                print(f"⚠️  Failed to initialize Supabase in WebScraper: {e}")
                print("📁 Using CSV fallback")
                self.use_supabase = False
        else:
            print("⚠️  Supabase not available - using CSV fallback")
            self.use_supabase = False

        # Configuration
        self.excluded_patterns = [
            '/wp-admin/',
            '/admin/',
            '/login',
            '/wp-login',
            '/dashboard',
            '/backend',
            '/api/',
            '/feed/',
            '/rss',
            '/xmlrpc',
            '/wp-json/',
            '/category/',
            '/tag/',
            '/author/',
            '/search',
            '.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp',
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
            '.zip', '.rar', '.tar', '.gz', '.7z'
        ]

    # Utility methods now delegate to specialized modules
    def normalize_url(self, url: str) -> str:
        """Normalize URL to ensure it has https://"""
        return self.url_utils.normalize_url(url)

    def validate_url(self, url: str) -> bool:
        """Validate URL format"""
        return self.url_utils.validate_url(url)

    def scrape_website(self, url: str) -> Dict:
        """Scrape a website and return structured data"""
        try:
            # Normalize and validate URL
            url = self.url_utils.normalize_url(url)
            if not self.url_utils.validate_url(url):
                raise ValueError(f"Invalid URL format: {url}")

            # Make request
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            # Decode content properly
            content = response.content.decode('utf-8', errors='ignore')

            # Parse HTML
            soup = BeautifulSoup(content, 'lxml')

            # Extract data using content extractor
            page_data = self.content_extractor.extract_page_data(soup)

            return {
                'title': page_data['title'],
                'url': url,
                'meta': page_data['meta'],
                'content': page_data['content'],
                'schema': page_data['schema'],
                'success': True
            }

        except requests.exceptions.RequestException as e:
            return {
                'title': f'Error scraping {url}',
                'url': url,
                'meta': '',
                'content': f'Error: {str(e)}',
                'schema': '{}',
                'success': False,
                'error': str(e)
            }
        except Exception as e:
            return {
                'title': f'Error processing {url}',
                'url': url,
                'meta': '',
                'content': f'Error: {str(e)}',
                'schema': '{}',
                'success': False,
                'error': str(e)
            }

    def save_to_supabase(self, data: Dict) -> bool:
        """Save scraped data to Supabase as PRIMARY storage"""
        if not self.use_supabase or not self.supabase_handler:
            print("   ❌ Supabase not configured - cannot save data")
            return False

        try:
            # Generate domain for Supabase
            from backend.data_processing.url_utils import URLUtils
            domain = URLUtils.extract_domain(data['url'])

            supabase_success = self.supabase_handler.save_data(data, domain)
            if supabase_success:
                print("   ✅ Saved to Supabase (primary storage)")
                return True
            else:
                print("   ❌ Failed to save to Supabase")
                return False
        except Exception as e:
            print(f"   ❌ Supabase save error: {e}")
            return False

    def save_discovered_url(self, url: str) -> bool:
        """Save a discovered URL to Supabase with placeholder data"""
        try:
            # Prepare placeholder row data
            row = {
                'title': 'DISCOVERED - Not yet scraped',
                'url': url,
                'meta': 'DISCOVERED',
                'content': 'DISCOVERED - URL found in sitemap, pending scraping',
                'schema': '{}',
                'status': 'discovered'
            }

            # Save to Supabase as primary storage
            if self.use_supabase and self.supabase_handler:
                try:
                    # Generate domain for Supabase
                    from backend.data_processing.url_utils import URLUtils
                    domain = URLUtils.extract_domain(url)

                    supabase_success = self.supabase_handler.save_data(row, domain)
                    if supabase_success:
                        print(f"   ✅ Saved discovered URL to Supabase: {url[:50]}...")
                        return True
                    else:
                        print(f"   ❌ Failed to save discovered URL to Supabase")
                        return False
                except Exception as e:
                    print(f"   ❌ Supabase save error: {e}")
                    return False
            else:
                print("   ❌ Supabase not configured - cannot save discovered URL")
                return False

        except Exception as e:
            print(f"Error saving discovered URL: {e}")
            return False

    def update_scraped_content(self, url: str, scraped_data: Dict) -> bool:
        """Update an existing row with scraped content in Supabase"""
        try:
            update_data = {
                'title': scraped_data.get('title', 'Error scraping'),
                'meta': scraped_data.get('meta', ''),
                'content': scraped_data.get('content', 'Error scraping'),
                'schema': scraped_data.get('schema', '{}'),
                'status': 'scraped' if scraped_data.get('success', False) else 'failed'
            }

            # Update in Supabase as primary storage
            if self.use_supabase and self.supabase_handler:
                try:
                    supabase_success = self.supabase_handler.update_row_by_url(url, update_data)
                    if supabase_success:
                        print(f"   ✅ Updated Supabase content for: {url[:50]}...")
                        return True
                    else:
                        print(f"   ❌ Failed to update Supabase for: {url[:50]}...")
                        return False
                except Exception as e:
                    print(f"   ❌ Supabase update error: {e}")
                    return False
            else:
                print("   ❌ Supabase not configured - cannot update content")
                return False

        except Exception as e:
            print(f"Error updating scraped content: {e}")
            return False

    def sync_csv_to_supabase(self, csv_path: str = None) -> Dict[str, int]:
        """Sync CSV data to Supabase for missing records"""
        synced_count = 0
        skipped_count = 0
        error_count = 0

        if not self.use_supabase or not self.supabase_handler:
            return {'synced': 0, 'skipped': 0, 'errors': 0, 'message': 'Supabase not available'}

        try:
            memory_dir = self.csv_handler.memory_dir

            # If specific CSV path provided, sync only that file
            if csv_path:
                csv_files = [csv_path] if os.path.exists(csv_path) else []
            else:
                # Get all CSV files
                csv_files = [os.path.join(memory_dir, f) for f in os.listdir(memory_dir)
                           if f.lower().endswith('.csv')]

            for csv_file in csv_files:
                try:
                    print(f"🔄 Syncing CSV file: {os.path.basename(csv_file)}")

                    with open(csv_file, 'r', encoding='utf-8') as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            try:
                                url = row.get('url', '').strip()
                                if not url:
                                    continue

                                # Check if this URL already exists in Supabase
                                existing = self.supabase_handler.get_data_by_url(url)
                                if existing:
                                    skipped_count += 1
                                    continue

                                # Prepare data for Supabase
                                from backend.data_processing.url_utils import URLUtils
                                domain = URLUtils.extract_domain(url)

                                supabase_data = {
                                    'title': row.get('title', ''),
                                    'url': url,
                                    'meta': row.get('meta', ''),
                                    'content': row.get('content', ''),
                                    'schema': row.get('schema', '{}'),
                                    'domain': domain,
                                    'status': row.get('status', 'scraped')
                                }

                                # Save to Supabase
                                if self.supabase_handler.save_data(supabase_data, domain):
                                    synced_count += 1
                                    print(f"   ✅ Synced to Supabase: {url[:50]}...")
                                else:
                                    error_count += 1

                            except Exception as e:
                                error_count += 1
                                print(f"   ❌ Error syncing row: {e}")

                except Exception as e:
                    print(f"❌ Error processing CSV file {csv_file}: {e}")
                    error_count += 1

            return {
                'synced': synced_count,
                'skipped': skipped_count,
                'errors': error_count,
                'message': f'Synced {synced_count} records, skipped {skipped_count}, {error_count} errors'
            }

        except Exception as e:
            return {
                'synced': 0,
                'skipped': 0,
                'errors': 1,
                'message': f'Sync failed: {e}'
            }

    def sync_supabase_to_csv(self, domain: str = None) -> Dict[str, int]:
        """Sync Supabase data to CSV files"""
        synced_count = 0
        skipped_count = 0
        error_count = 0

        if not self.use_supabase or not self.supabase_handler:
            return {'synced': 0, 'skipped': 0, 'errors': 0, 'message': 'Supabase not available'}

        try:
            # Get data from Supabase
            if domain:
                data = self.supabase_handler.get_data_by_domain(domain)
            else:
                data = self.supabase_handler.get_recent_data(1000)  # Get recent data

            for record in data:
                try:
                    url = record.get('url', '').strip()
                    if not url:
                        continue

                    # Generate CSV path
                    from backend.data_processing.url_utils import URLUtils
                    csv_domain = URLUtils.extract_domain(url)
                    csv_path = f'{self.csv_handler.memory_dir}/{csv_domain}.csv'

                    # Check if URL already exists in CSV
                    if os.path.exists(csv_path):
                        with open(csv_path, 'r', encoding='utf-8') as f:
                            reader = csv.DictReader(f)
                            existing_urls = [row.get('url', '') for row in reader]

                        if url in existing_urls:
                            skipped_count += 1
                            continue

                    # Prepare CSV data
                    csv_row = {
                        'title': record.get('title', ''),
                        'url': url,
                        'meta': record.get('meta', ''),
                        'content': record.get('content', ''),
                        'schema': record.get('schema', '{}')
                    }

                    # Save to CSV
                    if self.csv_handler.save_data(csv_row, csv_path):
                        synced_count += 1
                        print(f"   ✅ Synced to CSV: {url[:50]}...")
                    else:
                        error_count += 1

                except Exception as e:
                    error_count += 1
                    print(f"   ❌ Error syncing record: {e}")

            return {
                'synced': synced_count,
                'skipped': skipped_count,
                'errors': error_count,
                'message': f'Synced {synced_count} records, skipped {skipped_count}, {error_count} errors'
            }

        except Exception as e:
            return {
                'synced': 0,
                'skipped': 0,
                'errors': 1,
                'message': f'Sync failed: {e}'
            }

    def scrape_and_save(self, url: str) -> Dict:
        """Scrape a website and save to Supabase"""
        result = self.scrape_website(url)
        if result['success']:
            success = self.save_to_supabase(result)
            result['saved'] = success
        else:
            result['saved'] = False
        return result

    def discover_sitemap_collections(self, base_url: str) -> Dict:
        """Discover available sitemap collections without prompting"""
        print(f"🔍 Discovering sitemap collections for: {base_url}")

        # Use sitemap handler to discover sitemap
        sitemap_urls = self.sitemap_handler.discover_sitemap(base_url)
        if not sitemap_urls:
            print("❌ No sitemap found")
            return {
                'success': False,
                'error': 'No valid sitemap found. Please check if the website has a sitemap.',
                'collections': []
            }

        sitemap_url = sitemap_urls[0]
        print(f"📖 Found sitemap: {sitemap_url}")

        try:
            # Fetch and parse sitemap content
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'xml')

            # Check if it's a sitemap index
            if soup.find('sitemapindex'):
                print("📚 This is a sitemap index - parsing collections...")
                collection_urls = self.sitemap_handler.parse_sitemap_index(sitemap_url)
                collections = []

                if not collection_urls:
                    return {
                        'success': False,
                        'error': 'Sitemap index found but no collections could be parsed',
                        'collections': []
                    }

                print(f"🔍 Processing {len(collection_urls)} collections...")
                for collection_url in collection_urls:
                    print(f"📖 Scraping URLs from collection: {collection_url}")
                    urls = self.sitemap_handler.parse_sitemap_collection(collection_url, self.excluded_patterns)
                    url_count = len(urls)
                    print(f"📋 URLs extracted: {urls[:3]}...")  # Show first 3 URLs
                    collections.append({
                        'url': collection_url,
                        'url_count': url_count,
                        'urls': urls
                    })
                    print(f"📂 Found collection: {collection_url} ({url_count} URLs)")

                return {
                    'success': True,
                    'sitemap_url': sitemap_url,
                    'type': 'index',
                    'collections': collections,
                    'total_collections': len(collections)
                }

            else:
                # Direct sitemap with URLs
                print("📄 This is a direct sitemap - parsing URLs...")
                all_urls = self.sitemap_handler.parse_sitemap_collection(sitemap_url, self.excluded_patterns)
                print(f"📋 Direct sitemap URLs extracted: {all_urls[:3]}...")  # Show first 3 URLs

                if not all_urls:
                    return {
                        'success': False,
                        'error': 'Direct sitemap found but no URLs could be parsed',
                        'collections': []
                    }

                return {
                    'success': True,
                    'sitemap_url': sitemap_url,
                    'type': 'direct',
                    'collections': [{
                        'url': sitemap_url,
                        'url_count': len(all_urls),
                        'urls': all_urls
                    }],
                    'total_collections': 1
                }

        except Exception as e:
            print(f"❌ Error discovering collections: {e}")
            return {
                'success': False,
                'error': f'Error processing sitemap: {str(e)}',
                'collections': []
            }

    def check_supabase_connection(self) -> bool:
        """Check if Supabase connection is working"""
        if not self.use_supabase or not self.supabase_handler:
            return False

        try:
            # Try to get data count to test connection
            count = self.supabase_handler.get_data_count()
            return count >= 0  # If we get a count (including 0), connection is working
        except Exception:
            return False

    def get_supabase_stats(self) -> Dict[str, int]:
        """Get statistics from Supabase"""
        if not self.use_supabase or not self.supabase_handler:
            return {'total_records': 0, 'domains': 0}

        try:
            total_records = self.supabase_handler.get_data_count()
            domains = self.supabase_handler.get_domain_count()
            return {'total_records': total_records, 'domains': domains}
        except Exception:
            return {'total_records': 0, 'domains': 0}

    def get_collection_url_count(self, collection_url: str) -> int:
        """Get the number of URLs in a collection"""
        return self.sitemap_handler.get_collection_url_count(collection_url)

    def scrape_sitemap(self, base_url: str, selected_collections: List[str] = None) -> Dict:
        """Scrape entire sitemap with selected collections - save to Supabase as primary storage"""

        # Discover sitemap
        sitemap_urls = self.sitemap_handler.discover_sitemap(base_url)
        if not sitemap_urls:
            return {'success': False, 'error': 'No sitemap found', 'total_scraped': 0, 'total_saved': 0}

        sitemap_url = sitemap_urls[0]

        try:
            # Get all URLs from sitemap
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'xml')

            if soup.find('sitemapindex'):
                # Handle sitemap index
                collection_urls = self.sitemap_handler.parse_sitemap_index(sitemap_url)
                if not collection_urls:
                    return {'success': False, 'error': 'No collections found', 'total_scraped': 0, 'total_saved': 0}

                if selected_collections:
                    collection_urls = [url for url in collection_urls if url in selected_collections]

                all_urls = []
                for collection_url in collection_urls:
                    urls = self.sitemap_handler.parse_sitemap_collection(collection_url, self.excluded_patterns)
                    all_urls.extend(urls)
            else:
                # Handle direct sitemap
                all_urls = self.sitemap_handler.parse_sitemap_collection(sitemap_url, self.excluded_patterns)

            if not all_urls:
                return {'success': False, 'error': 'No URLs found', 'total_scraped': 0, 'total_saved': 0}

        except Exception as e:
            return {'success': False, 'error': str(e), 'total_scraped': 0, 'total_saved': 0}

        # Step 1: Save all discovered URLs to Supabase first
        discovered_urls = []
        for page_url in all_urls:
            if self.save_discovered_url(page_url):
                discovered_urls.append(page_url)

        # Step 2: Scrape each URL individually and update Supabase
        total_scraped = 0
        total_saved = 0

        for page_url in discovered_urls:
            try:
                result = self.scrape_website(page_url)
                if result['success']:
                    # Update the Supabase row with scraped content
                    success = self.update_scraped_content(page_url, result)
                    if success:
                        total_saved += 1
                    total_scraped += 1
            except Exception as e:
                # Mark as failed in Supabase
                failed_data = {
                    'title': 'SCRAPE FAILED',
                    'meta': 'FAILED',
                    'content': f'Error scraping: {str(e)}',
                    'schema': '{}',
                    'success': False
                }
                self.update_scraped_content(page_url, failed_data)

        # Return success based on Supabase operations
        if len(discovered_urls) > 0:
            return {
                'success': True,
                'total_scraped': total_scraped,
                'total_saved': total_saved,
                'total_urls_found': len(discovered_urls),
                'discovered_urls': discovered_urls
            }
        else:
            return {
                'success': False,
                'error': 'No URLs were saved to Supabase',
                'total_scraped': total_scraped,
                'total_saved': total_saved,
                'total_urls_found': len(discovered_urls)
            }

    def scrape_with_sitemap_option(self, url: str) -> Dict:
        """Scrape a URL with option to scrape entire sitemap"""
        print(f"🔗 Target URL: {url}")

        # Ask user if they want to scrape the whole sitemap
        if self.get_user_confirmation("Do you want to scrape the entire sitemap instead of just this single page?"):
            print("🌐 Switching to sitemap scraping mode...")
            result = self.scrape_sitemap(url)

            # Check if sitemap scraping succeeded
            if not result.get('success', False):
                print("❌ Sitemap scraping failed")
                if 'error' in result:
                    print(f"Error: {result['error']}")

            return result
        else:
            print("📄 Scraping single page...")
            return self.scrape_and_save(url)

    # Legacy methods - functionality moved to specialized modules

    def get_user_confirmation(self, message: str) -> bool:
        """Get user confirmation for scraping operation"""
        while True:
            response = input(f"{message} (y/n): ").strip().lower()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            else:
                print("Please enter 'y' for yes or 'n' for no.")
