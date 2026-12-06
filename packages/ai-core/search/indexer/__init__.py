"""
NexusAI Search Index

Inverted index with BM25 ranking.
No external search APIs.
"""

from .indexer import SearchIndex

__all__ = ['SearchIndex']
