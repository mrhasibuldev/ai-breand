"""
NexusAI Search Database

Local SQLite database for storing indexed documents.
No external database services.
"""

from .database import SearchDatabase

__all__ = ['SearchDatabase']
