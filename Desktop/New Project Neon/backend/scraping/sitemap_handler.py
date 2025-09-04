"""Sitemap discovery, parsing, and management utilities."""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urljoin


class SitemapHandler:
    """Handles sitemap discovery and parsing operations."""

    def __init__(self, session: requests.Session):
        self.session = session

    def discover_sitemap(self, base_url: str) -> List[str]:
        """Discover sitemap URLs from a base URL"""
        sitemap_urls = []

        # Clean the base URL
        base_url = base_url.rstrip('/')

        # Check if the provided URL is already a sitemap
        if base_url.lower().endswith(('.xml', '.xml.gz', 'sitemap')) or 'sitemap' in base_url.lower():
            print(f"🔍 Provided URL appears to be a sitemap: {base_url}")
            try:
                response = self.session.get(base_url, timeout=30)
                if response.status_code == 200:
                    content = response.text.lower()
                    if '<urlset' in content or '<sitemapindex' in content or 'sitemap' in content:
                        print(f"✅ Valid sitemap URL provided: {base_url}")
                        return [base_url]
                    else:
                        print(f"⚠️ URL provided but no sitemap content found: {base_url}")
                else:
                    print(f"❌ Sitemap URL not accessible: {base_url}")
            except Exception as e:
                print(f"❌ Error accessing provided sitemap URL: {str(e)[:100]}...")

        # Comprehensive list of potential sitemap locations
        potential_sitemaps = [
            # Standard sitemaps
            f"{base_url}/sitemap_index.xml",
            f"{base_url}/sitemap.xml",
            f"{base_url}/sitemap-index.xml",

            # WordPress specific
            f"{base_url}/wp-sitemap.xml",

            # Other CMS sitemaps
            f"{base_url}/sitemaps/sitemap.xml",
            f"{base_url}/sitemap/sitemap.xml",

            # Subdirectory variations
            f"{base_url}/en/sitemap.xml",
            f"{base_url}/de/sitemap.xml",
            f"{base_url}/fr/sitemap.xml",
            f"{base_url}/es/sitemap.xml",

            # Compressed versions
            f"{base_url}/sitemap.xml.gz",

            # Alternative formats
            f"{base_url}/sitemap.php",
            f"{base_url}/sitemap.txt",

            # Shopify and other platforms
            f"{base_url}/sitemap.xml.1",
            f"{base_url}/sitemap.xml.2",
        ]

        print("🔍 Looking for sitemaps...")

        for sitemap_url in potential_sitemaps:
            try:
                print(f"  Trying: {sitemap_url}")
                response = self.session.get(sitemap_url, timeout=30)

                if response.status_code == 200:
                    # Check if response contains valid XML
                    content = response.text.lower()
                    if '<urlset' in content or '<sitemapindex' in content or 'sitemap' in content:
                        print(f"✅ Found valid sitemap: {sitemap_url}")
                        sitemap_urls.append(sitemap_url)
                        break  # Use the first working sitemap
                    else:
                        print(f"⚠️ Found URL but no sitemap content: {sitemap_url}")
                else:
                    print(f"❌ HTTP {response.status_code}: {sitemap_url}")

            except Exception as e:
                print(f"❌ Failed to access {sitemap_url}: {str(e)[:100]}...")
                continue

        # If no sitemaps found, try checking robots.txt
        if not sitemap_urls:
            print("🔍 No sitemaps found, checking robots.txt...")
            robots_sitemaps = self._discover_sitemaps_from_robots(base_url)
            if robots_sitemaps:
                print(f"✅ Found {len(robots_sitemaps)} sitemaps from robots.txt")
                sitemap_urls.extend(robots_sitemaps)

        if not sitemap_urls:
            print("❌ No valid sitemaps found")

        return sitemap_urls

    def _discover_sitemaps_from_robots(self, base_url: str) -> List[str]:
        """Discover sitemaps from robots.txt"""
        robots_url = f"{base_url.rstrip('/')}/robots.txt"
        sitemap_urls = []

        try:
            print(f"  Checking robots.txt: {robots_url}")
            response = self.session.get(robots_url, timeout=30)

            if response.status_code == 200:
                content = response.text
                lines = content.split('\n')

                for line in lines:
                    line = line.strip().lower()
                    if line.startswith('sitemap:'):
                        sitemap_url = line.replace('sitemap:', '').strip()
                        print(f"  Found sitemap in robots.txt: {sitemap_url}")

                        # Test if the sitemap URL is accessible
                        try:
                            sitemap_response = self.session.get(sitemap_url, timeout=30)
                            if sitemap_response.status_code == 200:
                                sitemap_content = sitemap_response.text.lower()
                                if '<urlset' in sitemap_content or '<sitemapindex' in sitemap_content:
                                    print(f"  ✅ Valid sitemap from robots.txt: {sitemap_url}")
                                    sitemap_urls.append(sitemap_url)
                                else:
                                    print(f"  ⚠️ Invalid sitemap content from robots.txt: {sitemap_url}")
                            else:
                                print(f"  ❌ Sitemap from robots.txt not accessible: {sitemap_url}")
                        except Exception as e:
                            print(f"  ❌ Error testing sitemap from robots.txt: {sitemap_url} - {str(e)[:50]}...")

            else:
                print(f"  ❌ Robots.txt not found or accessible: {robots_url}")

        except Exception as e:
            print(f"  ❌ Error checking robots.txt: {str(e)[:100]}...")

        return sitemap_urls

    def parse_sitemap_index(self, sitemap_url: str) -> List[str]:
        """Parse sitemap index and return collection URLs"""
        collection_urls = []

        try:
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'xml')
            sitemaps = soup.find_all('sitemap')

            print(f"📋 Found {len(sitemaps)} sitemap collections")

            for sitemap in sitemaps:
                loc = sitemap.find('loc')
                if loc and loc.text:
                    collection_urls.append(loc.text.strip())
                    print(f"  └─ {loc.text.strip()}")

        except Exception as e:
            print(f"❌ Error parsing sitemap index: {e}")

        return collection_urls

    def parse_sitemap_collection(self, collection_url: str, excluded_patterns: list) -> List[str]:
        """Parse a sitemap collection and return page URLs"""
        page_urls = []

        try:
            response = self.session.get(collection_url, timeout=30)
            response.raise_for_status()

            content = response.text
            print(f"📄 Raw content preview: {content[:500]}...")

            # Try XML sitemap format first
            soup = BeautifulSoup(content, 'xml')
            urls = soup.find_all('url')

            if urls:
                print(f"📄 XML sitemap format detected - Found {len(urls)} URLs")
                for url in urls:
                    loc = url.find('loc')
                    if loc and loc.text:
                        page_url = loc.text.strip()
                        print(f"   Checking URL: {page_url}")
                        from backend.data_processing.url_utils import URLUtils
                        if URLUtils.is_content_page(page_url, excluded_patterns):
                            page_urls.append(page_url)
                            print(f"   ✅ Added: {page_url}")
                        else:
                            print(f"   ❌ Filtered out: {page_url}")
            else:
                # Try HTML table format
                soup = BeautifulSoup(content, 'html.parser')
                print("🔍 No XML URLs found, trying HTML table format...")

                # Look for table rows
                rows = soup.find_all('tr')
                if rows:
                    print(f"📊 Found {len(rows)} table rows")
                    for row in rows[1:]:  # Skip header row
                        cells = row.find_all(['td', 'th'])
                        if cells and len(cells) >= 1:
                            url_text = cells[0].get_text().strip()
                            if url_text and url_text.startswith('http'):
                                print(f"   Checking table URL: {url_text}")
                                from backend.data_processing.url_utils import URLUtils
                                if URLUtils.is_content_page(url_text, excluded_patterns):
                                    page_urls.append(url_text)
                                    print(f"   ✅ Added: {url_text}")
                                else:
                                    print(f"   ❌ Filtered out: {url_text}")

                # If no table found, try plain text URLs
                if not page_urls:
                    print("🔍 No table found, trying plain text URL extraction...")
                    import re
                    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
                    found_urls = re.findall(url_pattern, content)

                    print(f"📋 Found {len(found_urls)} potential URLs via regex")
                    for url in found_urls:
                        url = url.strip()
                        print(f"   Checking regex URL: {url}")
                        from backend.data_processing.url_utils import URLUtils
                        if URLUtils.is_content_page(url, excluded_patterns):
                            page_urls.append(url)
                            print(f"   ✅ Added: {url}")
                        else:
                            print(f"   ❌ Filtered out: {url}")

            print(f"✅ Filtered to {len(page_urls)} content pages")

        except Exception as e:
            print(f"❌ Error parsing sitemap collection: {e}")
            import traceback
            traceback.print_exc()

        return page_urls

    def get_collection_url_count(self, collection_url: str) -> int:
        """Get the number of URLs in a collection"""
        try:
            print(f"  📊 Counting URLs in: {collection_url}")
            response = self.session.get(collection_url, timeout=30)
            response.raise_for_status()

            content = response.text

            # Method 1: XML parsing
            try:
                soup = BeautifulSoup(content, 'xml')
                urls = soup.find_all('url')
                if urls:
                    print(f"  ✅ Found {len(urls)} URLs via XML parsing")
                    return len(urls)
            except Exception as xml_e:
                print(f"  ❌ XML parsing failed: {xml_e}")

            # Method 2: HTML table parsing
            try:
                soup = BeautifulSoup(content, 'html.parser')
                rows = soup.find_all('tr')
                if rows:
                    # Skip header row if it exists
                    data_rows = [row for row in rows if len(row.find_all(['td', 'th'])) >= 1]
                    url_count = len(data_rows) - 1 if data_rows else 0  # Subtract header
                    if url_count > 0:
                        print(f"  ✅ Found {url_count} URLs via HTML table parsing")
                        return url_count
            except Exception as html_e:
                print(f"  ❌ HTML parsing failed: {html_e}")

            # Method 3: Regex URL counting
            try:
                import re
                url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
                found_urls = re.findall(url_pattern, content)
                if found_urls:
                    print(f"  ✅ Found {len(found_urls)} URLs via regex")
                    return len(found_urls)
            except Exception as regex_e:
                print(f"  ❌ Regex parsing failed: {regex_e}")

            print("  ❌ No URLs found with any parsing method")
            return 0

        except Exception as e:
            print(f"  ❌ Error counting URLs in {collection_url}: {str(e)[:100]}...")
            return 0
