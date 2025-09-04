"""HTML content extraction and parsing utilities."""
import json
import re
from bs4 import BeautifulSoup
from typing import Dict


class ContentExtractor:
    """Extracts and parses content from HTML pages."""

    @staticmethod
    def extract_text_content(soup: BeautifulSoup) -> str:
        """Extract content from HTML and convert to markdown format"""
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Convert HTML to markdown
        markdown_content = ContentExtractor.html_to_markdown(soup)

        return markdown_content

    @staticmethod
    def html_to_markdown(soup: BeautifulSoup) -> str:
        """Convert HTML content to markdown format preserving structure"""
        markdown_parts = []

        # Process the main content area (typically article, main, or body)
        content_selectors = ['article', 'main', '.content', '.post-content', '.entry-content', 'body']
        content_element = None

        for selector in content_selectors:
            if selector.startswith('.'):
                content_element = soup.select_one(selector)
            else:
                content_element = soup.find(selector)
            if content_element:
                break

        # Fallback to body if no specific content area found
        if not content_element:
            content_element = soup.find('body') or soup

        # Process elements in order
        for element in content_element.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol', 'li', 'blockquote', 'pre', 'code', 'strong', 'em', 'a', 'br']):
            markdown_part = ContentExtractor.convert_element_to_markdown(element)
            if markdown_part.strip():
                markdown_parts.append(markdown_part)

        # Join with proper spacing
        content = '\n\n'.join(markdown_parts)

        # Clean up excessive whitespace
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = content.strip()

        return content

    @staticmethod
    def convert_element_to_markdown(element) -> str:
        """Convert individual HTML element to markdown"""
        tag_name = element.name

        if tag_name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            level = int(tag_name[1])
            text = element.get_text().strip()
            return f"{'#' * level} {text}"

        elif tag_name == 'p':
            text = element.get_text().strip()
            return text

        elif tag_name == 'ul':
            items = []
            for li in element.find_all('li', recursive=False):
                li_text = li.get_text().strip()
                items.append(f"- {li_text}")
            return '\n'.join(items)

        elif tag_name == 'ol':
            items = []
            for i, li in enumerate(element.find_all('li', recursive=False), 1):
                li_text = li.get_text().strip()
                items.append(f"{i}. {li_text}")
            return '\n'.join(items)

        elif tag_name == 'li':
            # Handle nested lists
            text = element.get_text().strip()
            return f"- {text}"

        elif tag_name == 'blockquote':
            text = element.get_text().strip()
            lines = text.split('\n')
            return '\n'.join(f"> {line}" for line in lines)

        elif tag_name == 'pre':
            text = element.get_text().strip()
            return f"```\n{text}\n```"

        elif tag_name == 'code':
            text = element.get_text().strip()
            # Check if it's inline code (no newlines) or block code
            if '\n' in text:
                return f"```\n{text}\n```"
            else:
                return f"`{text}`"

        elif tag_name == 'strong' or tag_name == 'b':
            text = element.get_text().strip()
            return f"**{text}**"

        elif tag_name == 'em' or tag_name == 'i':
            text = element.get_text().strip()
            return f"*{text}*"

        elif tag_name == 'a':
            text = element.get_text().strip()
            href = element.get('href', '')
            if text and href:
                return f"[{text}]({href})"
            elif text:
                return text
            else:
                return href

        elif tag_name == 'br':
            return '\n'

        else:
            # For other elements, just get the text
            text = element.get_text().strip()
            return text

    @staticmethod
    def extract_meta_data(soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            return meta_desc['content']

        # Fallback to og:description
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        if og_desc and og_desc.get('content'):
            return og_desc['content']

        return ""

    @staticmethod
    def extract_title(soup: BeautifulSoup) -> str:
        """Extract page title"""
        title = soup.find('title')
        if title:
            return title.get_text().strip()

        # Fallback to og:title
        og_title = soup.find('meta', attrs={'property': 'og:title'})
        if og_title and og_title.get('content'):
            return og_title['content']

        return "Untitled Page"

    @staticmethod
    def extract_schema_data(soup: BeautifulSoup) -> str:
        """Extract JSON-LD structured data"""
        # Get the raw HTML content
        html_content = str(soup)

        # Find all JSON-LD script blocks using regex
        json_ld_pattern = r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>'
        matches = re.findall(json_ld_pattern, html_content, re.DOTALL | re.IGNORECASE)

        if matches:
            schema_list = []
            for match in matches:
                # Clean up the JSON content
                json_content = match.strip()
                if json_content:
                    try:
                        schema_data = json.loads(json_content)
                        schema_list.append(schema_data)
                    except (json.JSONDecodeError, TypeError):
                        continue

            if schema_list:
                return json.dumps({
                    "@context": "https://schema.org",
                    "@graph": schema_list
                }, indent=2)

        return "{}"

    @classmethod
    def extract_page_data(cls, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract all page data in one go"""
        return {
            'title': cls.extract_title(soup),
            'meta': cls.extract_meta_data(soup),
            'content': cls.extract_text_content(soup),
            'schema': cls.extract_schema_data(soup)
        }
