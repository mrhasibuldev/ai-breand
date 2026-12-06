"""
NexusAI Ranking Algorithm

TF-IDF, BM25, and optional embedding-based ranking.
No external search APIs.
"""

from .ranking import RankingEngine

__all__ = ['RankingEngine']
