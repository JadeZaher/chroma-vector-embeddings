"""
Example 4: Persistent Vector Database

This example demonstrates:
- Creating a persistent ChromaDB that saves to disk
- Data persistence across multiple runs
- Adding data incrementally over time
- Avoiding duplicate entries
- Working with existing collections

Run this script multiple times to see persistence in action!
"""

import chromadb
import os
from datetime import datetime

# Define persistent storage path
PERSIST_DIR = "persistent_db"

print("="*60)
print("PERSISTENT VECTOR DATABASE EXAMPLE")
print("="*60)

# Create persistent client
client = chromadb.PersistentClient(path=PERSIST_DIR)

# Check if this is first run
first_run = not os.path.exists(PERSIST_DIR)

if first_run:
    print("\nFirst run detected - creating new database")
else:
    print(f"\nDatabase found at: {PERSIST_DIR}")
    print("Loading existing data...")

# Get or create collection
collection = client.get_or_create_collection(
    name="knowledge_base",
    metadata={"description": "Persistent knowledge base"}
)

print(f"Current documents in collection: {collection.count()}")

# Define some knowledge entries to add
knowledge_entries = {
    "entry_1": {
        "text": "Python was created by Guido van Rossum and first released in 1991",
        "metadata": {"topic": "programming", "language": "Python"}
    },
    "entry_2": {
        "text": "Vector databases store data as high-dimensional vectors for similarity search",
        "metadata": {"topic": "database", "type": "vector"}
    },
    "entry_3": {
        "text": "Machine learning models can be fine-tuned on specific datasets",
        "metadata": {"topic": "AI", "subtopic": "machine learning"}
    },
    "entry_4": {
        "text": "ChromaDB is an open-source embedding database",
        "metadata": {"topic": "database", "name": "ChromaDB"}
    },
    "entry_5": {
        "text": "Natural language processing enables computers to understand human language",
        "metadata": {"topic": "AI", "subtopic": "NLP"}
    }
}

# Get existing IDs to avoid duplicates
existing_ids = set(collection.get()['ids'])
print(f"Existing document IDs: {existing_ids if existing_ids else 'None'}")

# Add new entries (skip if already exists)
new_entries = 0
for entry_id, entry_data in knowledge_entries.items():
    if entry_id not in existing_ids:
        collection.add(
            documents=[entry_data["text"]],
            metadatas=[entry_data["metadata"]],
            ids=[entry_id]
        )
        new_entries += 1
        print(f"[OK] Added: {entry_id}")

if new_entries == 0:
    print("\nNo new entries added - all data already exists")
else:
    print(f"\n[OK] Added {new_entries} new entries")

print(f"\nTotal documents now: {collection.count()}")

# Demonstrate querying
print("\n" + "="*60)
print("QUERYING THE PERSISTENT DATABASE")
print("="*60)

queries = [
    "What programming languages are there?",
    "Tell me about databases",
    "artificial intelligence"
]

for query in queries:
    print(f"\nQuery: '{query}'")
    results = collection.query(
        query_texts=[query],
        n_results=2
    )

    print("Results:")
    for i, (doc, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0]), 1):
        print(f"  {i}. {doc[:80]}...")
        print(f"     Topic: {metadata.get('topic', 'N/A')}")

# Show all documents by topic
print("\n" + "="*60)
print("ALL DOCUMENTS BY TOPIC")
print("="*60)

all_docs = collection.get()
topics = {}
for doc, metadata, doc_id in zip(all_docs['documents'], all_docs['metadatas'], all_docs['ids']):
    topic = metadata.get('topic', 'unknown')
    if topic not in topics:
        topics[topic] = []
    topics[topic].append((doc_id, doc))

for topic, docs in topics.items():
    print(f"\n{topic.upper()}:")
    for doc_id, doc in docs:
        print(f"  - [{doc_id}] {doc[:60]}...")

print("\n" + "="*60)
print(f"Database persisted to: {os.path.abspath(PERSIST_DIR)}")
print("Run this script again to see persistent data!")
print("="*60)
