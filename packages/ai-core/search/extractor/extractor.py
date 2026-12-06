"""
NexusAI HTML Content Extraction Engine

Extracts clean text content from HTML without external APIs.
Uses BeautifulSoup for local HTML parsing.
"""

from typing import Dict, Optional, List
from dataclasses import dataclass
from bs4 import BeautifulSoup
import re


@dataclass
class ExtractedContent:
    """Extracted content from HTML"""
    url: str
    title: str
    description: str
    content: str
    links: List[str]
    metadata: Dict[str, str]


class HTMLExtractor:
    """
    Extract clean text content from HTML.
    Removes scripts, styles, navigation, and boilerplate.
    """

    def __init__(self):
        self.boilerplate_selectors = [
            'nav', 'footer', 'header', 'aside', 'sidebar',
            'script', 'style', 'noscript', 'iframe',
            '[class*="advertisement"]', '[class*="ad"]',
            '[class*="sidebar"]', '[class*="menu"]',
            '[id*="sidebar"]', '[id*="menu"]',
            '[class*="comment"]', '[id*="comment"]'
        ]

    def extract(self, html: str, url: str) -> ExtractedContent:
        """
        Extract clean content from HTML.

        Args:
            html: Raw HTML string
            url: Source URL

        Returns:
            ExtractedContent with title, description, content, links
        """
        soup = BeautifulSoup(html, 'html.parser')

        # Remove boilerplate
        for selector in self.boilerplate_selectors:
            for element in soup.select(selector):
                element.decompose()

        # Extract title
        title = self._extract_title(soup)

        # Extract description
        description = self._extract_description(soup)

        # Extract main content
        content = self._extract_content(soup)

        # Extract links
        links = self._extract_links(soup, url)

        # Extract metadata
        metadata = self._extract_metadata(soup)

        return ExtractedContent(
            url=url,
            title=title,
            description=description,
            content=content,
            links=links,
            metadata=metadata
        )

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text(strip=True)
        h1_tag = soup.find('h1')
        if h1_tag:
            return h1_tag.get_text(strip=True)
        return ""

    def _extract_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description"""
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:
            return meta_desc.get('content', '')
        # Fallback to first paragraph
        p_tag = soup.find('p')
        if p_tag:
            text = p_tag.get_text(strip=True)
            return text[:200] if len(text) > 200 else text
        return ""

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main content"""
        # Try to find main content area
        main_content = soup.find('main') or soup.find('article') or soup.find('div', class_='content')

        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            # Fallback to body
            body = soup.find('body')
            if body:
                text = body.get_text(separator='\n', strip=True)
            else:
                text = soup.get_text(separator='\n', strip=True)

        # Clean up whitespace
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = text.strip()

        return text

    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """Extract all links"""
        from urllib.parse import urljoin

        links = []
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(base_url, href)
            links.append(absolute_url)
        return links

    def _extract_metadata(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract meta tags"""
        metadata = {}

        # Common meta tags
        meta_tags = ['keywords', 'author', 'robots', 'viewport']
        for tag in meta_tags:
            meta = soup.find('meta', attrs={'name': tag})
            if meta:
                metadata[tag] = meta.get('content', '')

        # Open Graph tags
        og_tags = ['og:title', 'og:description', 'og:image', 'og:url']
        for tag in og_tags:
            meta = soup.find('meta', attrs={'property': tag})
            if meta:
                metadata[tag] = meta.get('content', '')

        return metadata

    def clean_text(self, text: str) -> str:
        """Clean extracted text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters (keep basic punctuation)
        text = re.sub(r'[^\w\s.,!?;:()\-"\'\u0980-\u09FF]', '', text)
        return text.strip()
