"""URL validation, normalization, and utility functions for web scraping."""
from urllib.parse import urlparse
import re


class URLUtils:
    """Utility class for URL operations."""

    @staticmethod
    def normalize_url(url: str) -> str:
        """Normalize URL to ensure it has https://"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url

    @staticmethod
    def validate_url(url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    @staticmethod
    def extract_domain(url: str) -> str:
        """Extract clean domain name from URL for filename"""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            if domain.startswith('www.'):
                domain = domain[4:]

            # Replace dots and other invalid filename characters
            domain = domain.replace('.', '_').replace('-', '_')
            domain = re.sub(r'[^\w_]', '', domain)
            return domain if domain else 'unknown_domain'
        except Exception:
            return 'unknown_domain'

    @staticmethod
    def is_content_page(url: str, excluded_patterns: list) -> bool:
        """Check if URL is a content page (not admin, feed, etc.)"""
        url_lower = url.lower()

        # Exclude URLs with forbidden patterns
        for pattern in excluded_patterns:
            if pattern.lower() in url_lower:
                return False

        # Must be an actual page URL (not just domain)
        parsed = urlparse(url)
        if not parsed.path or parsed.path == '/':
            return False

        # Should have reasonable path length
        if len(parsed.path) > 200:
            return False

        return True
