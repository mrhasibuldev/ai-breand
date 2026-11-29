"""
Initialize NexusAI Search Database with test documents
"""

import sys
import os

# Add the ai-core directory to path
ai_core_dir = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ai_core_dir)

from search.database.database import SearchDatabase
from search.engine import NexusAISearch

# Create database
db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'search', 'nexusai_search.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)

print(f"Creating search database at: {db_path}")

# Initialize database
db = SearchDatabase(db_path)

# Add test documents
test_docs = [
    {
        'document_id': 'doc1',
        'url': 'internal://nexusai/about',
        'title': 'About NexusAI',
        'content': 'NexusAI is an independent AI assistant built by Hasibul. It runs locally using Transformer models and does not depend on external AI services. The system supports Bengali, English, and Banglish languages.',
        'language': 'english',
        'checksum': 'test1'
    },
    {
        'document_id': 'doc2',
        'url': 'internal://nexusai/capabilities',
        'title': 'NexusAI Capabilities',
        'content': 'NexusAI can engage in conversations, answer questions, help with mathematical calculations, and provide reasoning assistance. It uses multiple specialized models including Core-01 for general tasks, Core-02 for reasoning, Core-03 for mathematics, and Core-04 for knowledge.',
        'language': 'english',
        'checksum': 'test2'
    },
    {
        'document_id': 'doc3',
        'url': 'internal://nexusai/bengali',
        'title': 'NexusAI Bengali Support',
        'content': 'নেক্সাসএআই বাংলা ভাষা সমর্থন করে। এটি বাংলা, ইংরেজি এবং বাংলিশ ভাষায় কথোপকথন করতে পারে। সিস্টেমটি স্থানীয়ভাবে চলে এবং কোনো বাহ্য এআই সার্ভিসের উপর নির্ভর করে না।',
        'language': 'bengali',
        'checksum': 'test3'
    },
    {
        'document_id': 'doc4',
        'url': 'internal://science/sky-blue',
        'title': 'Why the Sky is Blue',
        'content': 'The sky appears blue due to Rayleigh scattering. Sunlight contains all colors of the spectrum. When sunlight enters Earth\'s atmosphere, shorter wavelengths (blue and violet) are scattered more than longer wavelengths (red and orange). Our eyes are more sensitive to blue light, so we see the sky as blue.',
        'language': 'english',
        'checksum': 'test4'
    },
    {
        'document_id': 'doc5',
        'url': 'internal://math/basics',
        'title': 'Basic Mathematics',
        'content': 'Mathematics includes arithmetic operations like addition, subtraction, multiplication, and division. For example, 2 + 2 = 4, 10 * 15 = 150, and 100 / 4 = 25. These operations form the foundation of more complex mathematical concepts.',
        'language': 'english',
        'checksum': 'test5'
    }
]

# Insert documents
for doc in test_docs:
    # Simulate chunking
    content = doc['content']
    chunks = []
    words = content.split()
    chunk_size = 20
    for i in range(0, len(words), chunk_size):
        chunk_text = ' '.join(words[i:i+chunk_size])
        chunk_id = f"{doc['document_id']}_chunk_{i//chunk_size}"
        chunks.append({
            'chunk_id': chunk_id,
            'position': i // chunk_size,
            'text': chunk_text,
            'token_count': len(chunk_text.split())
        })
    
    # Insert document
    db.insert_document(
        document_id=doc['document_id'],
        url=doc['url'],
        title=doc['title'],
        content=doc['content'],
        language=doc['language'],
        checksum=doc['checksum'],
        chunk_count=len(chunks)
    )
    
    # Insert chunks
    for chunk in chunks:
        db.insert_chunk(
            chunk_id=chunk['chunk_id'],
            document_id=doc['document_id'],
            position=chunk['position'],
            text=chunk['text'],
            token_count=chunk['token_count']
        )
    
    print(f"Inserted document: {doc['title']}")

print(f"\nDatabase initialized with {len(test_docs)} documents")
print(f"Database path: {db_path}")

# Test search
print("\nInitializing search engine...")
search_engine = NexusAISearch(db_path=db_path)

# Test queries
test_queries = [
    "What is NexusAI?",
    "Why is the sky blue?",
    "Basic mathematics"
]

for query in test_queries:
    print(f"\nQuery: {query}")
    results = search_engine.search(query, top_k=3)
    print(f"Results: {len(results)}")
    for i, result in enumerate(results):
        print(f"  {i+1}. {result.get('title', 'N/A')} - {result.get('snippet', 'N/A')[:50]}...")

print("\nSearch database initialization complete!")
