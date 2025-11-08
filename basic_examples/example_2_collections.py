"""
Example 2: Working with Collections and Metadata

This example demonstrates:
- Creating collections with metadata
- Adding documents with custom metadata
- Persistent storage
- Retrieving specific documents
"""

import chromadb

# Create a persistent client (data saved to disk)
client = chromadb.PersistentClient(path="chroma_data")

# Get or create a collection
collection = client.get_or_create_collection(
    name="articles",
    metadata={"description": "A collection of article snippets"}
)

# Add documents with metadata
documents = [
    "Quantum computing uses quantum bits or qubits",
    "The Python programming language was created by Guido van Rossum",
    "The Great Wall of China is visible from space",
    "Coffee is one of the most popular beverages in the world",
    "Neural networks are inspired by the human brain"
]

metadatas = [
    {"category": "science", "topic": "quantum computing", "year": 2023},
    {"category": "technology", "topic": "programming", "year": 1991},
    {"category": "history", "topic": "architecture", "year": 2020},
    {"category": "food", "topic": "beverages", "year": 2023},
    {"category": "technology", "topic": "AI", "year": 2023}
]

ids = [f"article_{i}" for i in range(len(documents))]

# Clear existing data for this demo
if collection.count() > 0:
    collection.delete(ids=ids)

# Add documents with metadata
collection.add(
    documents=documents,
    metadatas=metadatas,
    ids=ids
)

print(f"Added {collection.count()} documents to collection\n")

# Query and show results with metadata
query = "artificial intelligence and computing"
results = collection.query(
    query_texts=[query],
    n_results=3
)

print(f"Query: '{query}'")
print("\nResults with metadata:")
for i, (doc, metadata, doc_id) in enumerate(zip(
    results['documents'][0],
    results['metadatas'][0],
    results['ids'][0]
)):
    print(f"\n{i+1}. ID: {doc_id}")
    print(f"   Document: {doc}")
    print(f"   Category: {metadata['category']}")
    print(f"   Topic: {metadata['topic']}")
    print(f"   Year: {metadata['year']}")

# Get specific documents by ID
print("\n" + "="*60)
print("Retrieving specific document by ID:")
specific_doc = collection.get(ids=["article_1"])
print(f"Document: {specific_doc['documents'][0]}")
print(f"Metadata: {specific_doc['metadatas'][0]}")

# Get all documents in collection
print("\n" + "="*60)
print("All documents in collection:")
all_docs = collection.get()
for doc_id, doc in zip(all_docs['ids'], all_docs['documents']):
    print(f"- {doc_id}: {doc}")

print("\nData persisted to 'chroma_data' directory")
