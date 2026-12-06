"""
NexusAI Document Processing Engine

Processes raw text into searchable units using local NLP libraries.
No external AI APIs — uses NLTK for tokenization.
"""

import re
from typing import List, Dict, Optional
from dataclasses import dataclass
import hashlib


@dataclass
class ProcessedDocument:
    """Processed document with chunks"""
    document_id: str
    url: str
    title: str
    content: str
    chunks: List[Dict]
    language: str
    checksum: str


class TextChunker:
    """Splits text into overlapping chunks"""

    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks.

        Args:
            text: Input text

        Returns:
            List of text chunks
        """
        sentences = self._split_sentences(text)
        chunks = []
        current_chunk = []
        current_length = 0

        for sentence in sentences:
            # Add sentence if chunk not full
            if current_length + len(sentence) <= self.chunk_size:
                current_chunk.append(sentence)
                current_length += len(sentence)
            else:
                # Save current chunk if not empty
                if current_chunk:
                    chunks.append(' '.join(current_chunk))

                # Start new chunk with overlap
                current_chunk = current_chunk[-self.overlap:] if len(current_chunk) > self.overlap else []
                current_chunk.append(sentence)
                current_length = sum(len(s) for s in current_chunk)

        # Add final chunk
        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks

    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitting"""
        # Split on common sentence terminators
        sentences = re.split(r'[.!?।]+', text)
        return [s.strip() for s in sentences if s.strip()]


class DocumentProcessor:
    """
    Process raw text into searchable units.
    Uses local NLP libraries (NLTK) — no external AI APIs.
    """

    def __init__(self):
        self.chunker = TextChunker()
        self.stop_words = self._load_stop_words()

    def _load_stop_words(self) -> set:
        """Load stop words for multiple languages"""
        # Basic stop words for English and Bengali
        english = {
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
            'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against'
        }

        bengali = {
            'এবং', 'অথবা', 'কিন্তু', 'যে', 'কিন্তু', 'তাই', 'তাহলে', 'এই',
            'ওই', 'যেটা', 'যা', 'কি', 'কী', 'কখন', 'কোথায়', 'কোথা',
            'কোথায়', 'কেন', 'কার', 'কারণ', 'কিভাবে', 'কিভাবেই', 'সব',
            'সবাই', 'সবকিছু', 'আমি', 'তুমি', 'সে', 'আমরা', 'তোমরা',
            'তারা', 'আমার', 'তোমার', 'তার', 'আমাদের', 'তোমাদের',
            'তাদের', 'একটা', 'একটি', 'কিছু', 'কিছুই', 'কোন', 'কোনো',
            'এক', 'দুই', 'তিন', 'চার', 'পাঁচ', 'ছয়', 'সাত', 'আট',
            'নয়', 'দশ', 'হয়', 'হয়েছে', 'হয়েছিল', 'হবে', 'হবেন',
            'আছে', 'ছিল', 'ছিলো', 'থাকে', 'থাকেন', 'থাকবে', 'থাকবেন',
            'যায়', 'যায়নি', 'যাওয়া', 'যাওয়ার', 'যাও', 'যাওয়া', 'যাওয়া',
            'আসে', 'আসেন', 'আসবে', 'আসবেন', 'পারে', 'পারেন', 'পারবে',
            'পারবেন', 'চাই', 'চাইলে', 'চাইবে', 'চাইবেন', 'দেয়', 'দেওয়া',
            'দেওয়া', 'দেওয়ার', 'দিলেন', 'দিলাম', 'দিবে', 'দিবেন',
            'নিয়ে', 'নিয়ে', 'নেয়', 'নেওয়া', 'নেওয়া', 'নেওয়ার', 'প্রথম',
            'দ্বিতীয়', 'তৃতীয়', 'শেষ', 'মধ্যে', 'মধ্যেই', 'মধ্যেও',
            'পরে', 'পরেই', 'পরেও', 'আগে', 'আগেই', 'আগেও', 'শুধু',
            'শুধুই', 'মাত্র', 'এখন', 'এখনই', 'আজ', 'আজই', 'গতকাল',
            'কাল', 'কালই', 'সকালে', 'দুপুরে', 'সন্ধ্যায়', 'রাতে', 'প্রতি',
            'প্রতিটি', 'অনেক', 'অনেকে', 'অনেকেই', 'কিছুই', 'কিছুও',
            'অন্য', 'অন্যান্য', 'অন্যদের', 'অন্যকিছু', 'একই', 'একইভাবে',
            'ভিন্ন', 'ভিন্নভাবে', 'একসাথে', 'একসাথেই', 'একত্রে', 'একত্রেই'
        }

        return english | bengali

    def tokenize(self, text: str) -> List[str]:
        """
        Tokenize text into words.

        Args:
            text: Input text

        Returns:
            List of tokens
        """
        # Remove punctuation but keep alphanumeric
        text = re.sub(r'[^\w\s\u0980-\u09FF]', ' ', text)
        # Split on whitespace
        tokens = text.split()
        # Remove stop words
        tokens = [t for t in tokens if t.lower() not in self.stop_words]
        return tokens

    def detect_language(self, text: str) -> str:
        """
        Detect language based on script.

        Args:
            text: Input text

        Returns:
            Language code ('en', 'bn', 'mixed')
        """
        bengali_chars = set('\u0980-\u09FF')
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

    def calculate_checksum(self, content: str) -> str:
        """Calculate SHA-256 checksum of content"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def process(self, url: str, title: str, content: str) -> ProcessedDocument:
        """
        Process document into searchable chunks.

        Args:
            url: Document URL
            title: Document title
            content: Document content

        Returns:
            ProcessedDocument with chunks
        """
        # Generate document ID
        document_id = hashlib.md5(url.encode('utf-8')).hexdigest()

        # Detect language
        language = self.detect_language(content)

        # Chunk content
        text_chunks = self.chunker.chunk(content)

        # Process chunks
        processed_chunks = []
        for i, chunk_text in enumerate(text_chunks):
            tokens = self.tokenize(chunk_text)
            processed_chunks.append({
                'chunk_id': f"{document_id}_{i}",
                'position': i,
                'text': chunk_text,
                'tokens': tokens,
                'token_count': len(tokens)
            })

        # Calculate checksum
        checksum = self.calculate_checksum(content)

        return ProcessedDocument(
            document_id=document_id,
            url=url,
            title=title,
            content=content,
            chunks=processed_chunks,
            language=language,
            checksum=checksum
        )

    def deduplicate(self, documents: List[ProcessedDocument]) -> List[ProcessedDocument]:
        """
        Remove duplicate documents based on checksum.

        Args:
            documents: List of processed documents

        Returns:
            Deduplicated list
        """
        seen_checksums = set()
        unique = []

        for doc in documents:
            if doc.checksum not in seen_checksums:
                seen_checksums.add(doc.checksum)
                unique.append(doc)

        removed = len(documents) - len(unique)
        if removed > 0:
            print(f"[Processor] Removed {removed} duplicate documents")

        return unique
