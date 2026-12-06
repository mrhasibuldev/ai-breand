"""
NexusAI Web Crawler

Respects robots.txt, rate limits, and privacy.
No external search APIs — direct HTTP requests only.
"""

from .crawler import WebCrawler, RobotsParser, RateLimiter, CrawlConfig

__all__ = ['WebCrawler', 'RobotsParser', 'RateLimiter', 'CrawlConfig']
