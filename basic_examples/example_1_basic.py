"""
Example 1: Basic Chroma Vector Database Usage

This example demonstrates:
- Creating a Chroma client
- Creating a collection
- Adding documents with embeddings
- Querying similar documents
"""

import chromadb

# Initialize Chroma client (in-memory)
client = chromadb.Client()

# Create a collection
collection = client.create_collection(name="my_collection")

# Add some documents
documents = [
    "The cat sits on the mat",
    "The dog plays in the garden",
    "Python is a programming language",
    "JavaScript is used for web development",
    "Machine learning is a subset of artificial intelligence"
]

# Add documents to collection with auto-generated IDs
collection.add(
    documents=documents,
    ids=[f"id{i}" for i in range(len(documents))]
)

print("Documents added to collection!")
print(f"Total documents in collection: {collection.count()}\n")

# Query for similar documents
query_text = "Tell me about cats and dogs"
results = collection.query(
    query_texts=[query_text],
    n_results=2
)

print(f"Query: '{query_text}'")
print("\nTop 2 similar documents:")
for i, (doc, distance) in enumerate(zip(results['documents'][0], results['distances'][0])):
    print(f"{i+1}. {doc}")
    print(f"   Distance: {distance:.4f}\n")

# Query about programming
query_text_2 = "programming languages"
results_2 = collection.query(
    query_texts=[query_text_2],
    n_results=2
)

print(f"Query: '{query_text_2}'")
print("\nTop 2 similar documents:")
for i, (doc, distance) in enumerate(zip(results_2['documents'][0], results_2['distances'][0])):
    print(f"{i+1}. {doc}")
    print(f"   Distance: {distance:.4f}\n")
