"""
NexusAI Query Processing Engine

Processes user queries for search.
No external AI APIs for basic processing.
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class ProcessedQuery:
    """Processed query with tokens and metadata"""
    original: str
    tokens: List[str]
    language: str
    is_boolean: bool
    is_phrase: bool
    operators: List[str]


class QueryProcessor:
    """
    Process user queries for search.
    Local processing only — no external AI APIs.
    """

    def __init__(self):
        self.stop_words = {
            'a', 'an', 'the', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'shall', 'can', 'need', 'dare',
            'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between',
            'into', 'through', 'during', 'before', 'after', 'above', 'below',
            'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over',
            'under', 'again', 'further', 'then', 'once', 'here', 'there',
            'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each',
            'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
            'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very',
            'just', 'and', 'but', 'if', 'or', 'because', 'as', 'until',
            'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against',
            'এবং', 'অথবা', 'কিন্তু', 'যে', 'তাই', 'তাহলে', 'এই', 'ওই',
            'কি', 'কী', 'কখন', 'কোথায়', 'কেন', 'কার', 'কারণ', 'কিভাবে',
            'সব', 'সবাই', 'সবকিছু', 'আমি', 'তুমি', 'সে', 'আমরা', 'তোমরা',
            'তারা', 'আমার', 'তোমার', 'তার', 'আমাদের', 'তোমাদের',
            'তাদের', 'একটা', 'একটি', 'কিছু', 'কিছুই', 'কোন', 'কোনো',
            'এক', 'দুই', 'তিন', 'চার', 'পাঁচ', 'ছয়', 'সাত', 'আট',
            'নয়', 'দশ', 'হয়', 'হয়েছে', 'হয়েছিল', 'হবে', 'হবেন',
            'আছে', 'ছিল', 'ছিলো', 'থাকে', 'থাকেন', 'থাকবে', 'থাকবেন',
            'যায়', 'যায়নি', 'যাওয়া', 'যাওয়ার', 'যাও', 'আসে', 'আসেন',
            'আসবে', 'আসবেন', 'পারে', 'পারেন', 'পারবে', 'পারবেন',
            'চাই', 'চাইলে', 'চাইবে', 'চাইবেন', 'দেয়', 'দেওয়া', 'দিলেন',
            'দিলাম', 'দিবে', 'দিবেন', 'নিয়ে', 'নেয়', 'নেওয়া', 'নেওয়ার',
            'প্রথম', 'দ্বিতীয়', 'তৃতীয়', 'শেষ', 'মধ্যে', 'পরে', 'আগে',
            'শুধু', 'শুধুই', 'মাত্র', 'এখন', 'আজ', 'গতকাল', 'কাল',
            'সকালে', 'দুপুরে', 'সন্ধ্যায়', 'রাতে', 'প্রতি', 'প্রতিটি',
            'অনেক', 'অনেকে', 'অনেকেই', 'কিছুই', 'কিছুও', 'অন্য', 'অন্যান্য',
            'অন্যদের', 'অন্যকিছু', 'একই', 'একইভাবে', 'ভিন্ন', 'ভিন্নভাবে',
            'একসাথে', 'একসাথেই', 'একত্রে', 'একত্রেই'
        }

    def detect_language(self, text: str) -> str:
        """Detect query language"""
        bengali_count = sum(1 for c in text if '\u0980' <= c <= '\u09FF')
        total_chars = len(text)

        if total_chars == 0:
            return 'unknown'

        bengali_ratio = bengali_count / total_chars

        if bengali_ratio > 0.3:
            return 'bn'
        elif bengali_ratio > 0.05:
            return 'mixed'
        else:
            return 'en'

    def tokenize(self, text: str) -> List[str]:
        """Tokenize query text"""
        # Remove punctuation but keep alphanumeric
        text = re.sub(r'[^\w\s\u0980-\u09FF]', ' ', text)
        # Split on whitespace
        tokens = text.split()
        # Remove stop words
        tokens = [t for t in tokens if t.lower() not in self.stop_words]
        return tokens

    def detect_operators(self, text: str) -> List[str]:
        """Detect boolean operators in query"""
        operators = []
        if ' AND ' in text.upper():
            operators.append('AND')
        if ' OR ' in text.upper():
            operators.append('OR')
        if ' NOT ' in text.upper():
            operators.append('NOT')
        return operators

    def is_phrase_query(self, text: str) -> bool:
        """Check if query is a phrase search"""
        return text.startswith('"') and text.endswith('"')

    def expand_query(self, tokens: List[str]) -> List[str]:
        """
        Expand query with synonyms (basic implementation).

        Args:
            tokens: Original tokens

        Returns:
            Expanded tokens
        """
        # Basic synonym mapping
        synonyms = {
            'ai': ['artificial intelligence', 'machine learning'],
            'ml': ['machine learning'],
            'search': ['find', 'lookup'],
            'কৃত্রিম': ['artificial'],
            'বুদ্ধিমত্তা': ['intelligence']
        }

        expanded = []
        for token in tokens:
            expanded.append(token)
            if token.lower() in synonyms:
                expanded.extend(synonyms[token.lower()])

        return expanded

    def process(self, query: str) -> ProcessedQuery:
        """
        Process user query.

        Args:
            query: Raw query string

        Returns:
            ProcessedQuery with tokens and metadata
        """
        # Detect language
        language = self.detect_language(query)

        # Detect phrase query
        is_phrase = self.is_phrase_query(query)

        # Detect boolean operators
        operators = self.detect_operators(query)
        is_boolean = len(operators) > 0

        # For phrase queries, remove quotes and treat as single token
        if is_phrase:
            clean_query = query.strip('"')
            tokens = [clean_query]
        else:
            # Tokenize
            tokens = self.tokenize(query)

            # Expand query
            tokens = self.expand_query(tokens)

        return ProcessedQuery(
            original=query,
            tokens=tokens,
            language=language,
            is_boolean=is_boolean,
            is_phrase=is_phrase,
            operators=operators
        )
