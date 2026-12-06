"""
NexusAI Document Processing Engine

Processes raw text into searchable units using local NLP libraries.
"""

from .processor import DocumentProcessor, TextChunker

__all__ = ['DocumentProcessor', 'TextChunker']
