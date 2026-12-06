"""
NexusAI Web Crawler — Independent Web Crawling with robots.txt and Rate Limiting
"""

import urllib.robotparser
import urllib.parse
import time
import socket
from typing import Set, Dict, Optional, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import requests
from urllib.parse import urljoin, urlparse
import hashlib


@dataclass
class CrawlConfig:
    """Crawler configuration"""
    user_agent: str = "NexusAI-Crawler/1.0 (+https://github.com/mrhasibuldev/ai-breand)"
    max_depth: int = 3
    max_pages_per_domain: int = 1000
    timeout: int = 10
    request_delay: float = 1.0  # seconds between requests
    max_retries: int = 3
    respect_robots: bool = True
    allowed_schemes: Set[str] = field(default_factory=lambda: {'http', 'https'})


class RobotsParser:
    """Robots.txt parser with caching"""

    def __init__(self):
        self.parsers: Dict[str, urllib.robotparser.RobotFileParser] = {}
        self.cache_expiry: Dict[str, datetime] = {}
        self.cache_duration = timedelta(hours=24)

    def can_fetch(self, url: str, user_agent: str = '*') -> bool:
        """Check if URL can be fetched according to robots.txt"""
        parsed = urlparse(url)
        domain = f"{parsed.scheme}://{parsed.netloc}"

        # Check cache
        if domain in self.parsers:
            if datetime.now() < self.cache_expiry[domain]:
                return self.parsers[domain].can_fetch(user_agent, url)

        # Fetch robots.txt
        robots_url = f"{domain}/robots.txt"
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.set_url(robots_url)
            rp.read()
            self.parsers[domain] = rp
            self.cache_expiry[domain] = datetime.now() + self.cache_duration
            return rp.can_fetch(user_agent, url)
        except Exception as e:
            # If robots.txt fails, allow crawl (conservative)
            print(f"[RobotsParser] Failed to fetch robots.txt for {domain}: {e}")
            return True


class RateLimiter:
    """Rate limiter per domain"""

    def __init__(self, min_delay: float = 1.0):
        self.min_delay = min_delay
        self.last_request_time: Dict[str, float] = {}

    def wait(self, domain: str):
        """Wait if necessary to respect rate limit"""
        now = time.time()
        if domain in self.last_request_time:
            elapsed = now - self.last_request_time[domain]
            if elapsed < self.min_delay:
                sleep_time = self.min_delay - elapsed
                time.sleep(sleep_time)
        self.last_request_time[domain] = time.time()


class WebCrawler:
    """
    Independent web crawler with robots.txt and rate limiting support.
    No external search APIs — direct HTTP requests only.
    """

    def __init__(self, config: Optional[CrawlConfig] = None):
        self.config = config or CrawlConfig()
        self.robots_parser = RobotsParser()
        self.rate_limiter = RateLimiter(self.config.request_delay)
        self.visited_urls: Set[str] = set()
        self.crawled_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()

    def normalize_url(self, url: str) -> str:
        """Normalize URL"""
        parsed = urlparse(url)
        return parsed._replace(
            fragment='',
            params=''
        ).geturl()

    def is_allowed(self, url: str) -> bool:
        """Check if URL is allowed to crawl"""
        parsed = urlparse(url)

        # Check scheme
        if parsed.scheme not in self.config.allowed_schemes:
            return False

        # Check robots.txt
        if self.config.respect_robots:
            if not self.robots_parser.can_fetch(url, self.config.user_agent):
                print(f"[Crawler] Blocked by robots.txt: {url}")
                return False

        return True

    def fetch(self, url: str) -> Optional[requests.Response]:
        """Fetch URL with retry logic"""
        parsed = urlparse(url)
        domain = f"{parsed.scheme}://{parsed.netloc}"

        # Rate limit
        self.rate_limiter.wait(domain)

        # Check robots.txt
        if not self.is_allowed(url):
            return None

        # Fetch with retry
        for attempt in range(self.config.max_retries):
            try:
                response = requests.get(
                    url,
                    headers={'User-Agent': self.config.user_agent},
                    timeout=self.config.timeout,
                    allow_redirects=True
                )
                response.raise_for_status()
                return response
            except requests.exceptions.RequestException as e:
                print(f"[Crawler] Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self.failed_urls.add(url)
                    return None

    def extract_links(self, base_url: str, html: str) -> List[str]:
        """Extract links from HTML (basic implementation)"""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, 'html.parser')
        links = []

        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(base_url, href)
            normalized = self.normalize_url(absolute_url)
            links.append(normalized)

        return links

    def crawl(self, seed_urls: List[str], max_pages: Optional[int] = None) -> Dict[str, str]:
        """
        Crawl from seed URLs with depth limit.

        Args:
            seed_urls: Starting URLs
            max_pages: Maximum pages to crawl (None for unlimited within config)

        Returns:
            Dict mapping URL → HTML content
        """
        results = {}
        queue = [(url, 0) for url in seed_urls]  # (url, depth)
        domain_counts: Dict[str, int] = {}

        while queue:
            url, depth = queue.pop(0)

            # Check limits
            if max_pages and len(results) >= max_pages:
                break

            if depth > self.config.max_depth:
                continue

            normalized = self.normalize_url(url)

            # Skip if already visited
            if normalized in self.visited_urls:
                continue

            self.visited_urls.add(normalized)

            # Domain limit
            parsed = urlparse(url)
            domain = f"{parsed.scheme}://{parsed.netloc}"
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
            if domain_counts[domain] > self.config.max_pages_per_domain:
                continue

            # Fetch
            print(f"[Crawler] Crawling ({depth}): {url}")
            response = self.fetch(url)

            if response is None:
                continue

            html = response.text
            results[normalized] = html
            self.crawled_urls.add(normalized)

            # Extract links for next level
            if depth < self.config.max_depth:
                links = self.extract_links(url, html)
                for link in links:
                    if link not in self.visited_urls:
                        queue.append((link, depth + 1))

        print(f"[Crawler] Crawled {len(results)} pages, {len(self.failed_urls)} failed")
        return results

    def get_stats(self) -> Dict[str, int]:
        """Get crawler statistics"""
        return {
            'visited': len(self.visited_urls),
            'crawled': len(self.crawled_urls),
            'failed': len(self.failed_urls)
        }
