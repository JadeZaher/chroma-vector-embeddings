"""
Example 3: Metadata Filtering

This example demonstrates:
- Filtering results by metadata
- Using where clauses for complex queries
- Combining semantic search with metadata filters
"""

import chromadb

# Initialize client
client = chromadb.Client()

# Create collection
collection = client.create_collection(name="products")

# Add product data
products = [
    "Wireless Bluetooth headphones with noise cancellation",
    "4K Ultra HD Smart TV with HDR",
    "Ergonomic office chair with lumbar support",
    "Stainless steel water bottle 32oz",
    "Mechanical gaming keyboard with RGB lighting",
    "Organic green tea 100 bags",
    "Running shoes with gel cushioning",
    "Portable laptop stand aluminum",
    "Coffee maker with programmable timer",
    "Yoga mat non-slip 6mm thick"
]

metadatas = [
    {"category": "electronics", "price": 89.99, "in_stock": True},
    {"category": "electronics", "price": 599.99, "in_stock": True},
    {"category": "furniture", "price": 249.99, "in_stock": False},
    {"category": "kitchen", "price": 19.99, "in_stock": True},
    {"category": "electronics", "price": 129.99, "in_stock": True},
    {"category": "food", "price": 12.99, "in_stock": True},
    {"category": "sports", "price": 79.99, "in_stock": True},
    {"category": "electronics", "price": 39.99, "in_stock": True},
    {"category": "kitchen", "price": 89.99, "in_stock": False},
    {"category": "sports", "price": 29.99, "in_stock": True}
]

ids = [f"prod_{i}" for i in range(len(products))]

collection.add(
    documents=products,
    metadatas=metadatas,
    ids=ids
)

print(f"Added {collection.count()} products\n")
print("="*60)

# Example 1: Filter by category
print("\n1. Filter: Only electronics")
results = collection.query(
    query_texts=["computer accessories"],
    n_results=3,
    where={"category": "electronics"}
)

for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
    print(f"- {doc}")
    print(f"  Price: ${metadata['price']}, Category: {metadata['category']}")

# Example 2: Filter by price range
print("\n" + "="*60)
print("\n2. Filter: Products under $50")
results = collection.query(
    query_texts=["affordable items"],
    n_results=5,
    where={"price": {"$lt": 50}}
)

for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
    print(f"- {doc}")
    print(f"  Price: ${metadata['price']}")

# Example 3: Filter by stock status
print("\n" + "="*60)
print("\n3. Filter: In-stock items only")
results = collection.query(
    query_texts=["home office equipment"],
    n_results=3,
    where={"in_stock": True}
)

for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
    print(f"- {doc}")
    print(f"  Price: ${metadata['price']}, In Stock: {metadata['in_stock']}")

# Example 4: Complex filter - electronics under $100 that are in stock
print("\n" + "="*60)
print("\n4. Complex Filter: Electronics under $100 in stock")
results = collection.query(
    query_texts=["electronic gadgets"],
    n_results=5,
    where={
        "$and": [
            {"category": "electronics"},
            {"price": {"$lt": 100}},
            {"in_stock": True}
        ]
    }
)

for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
    print(f"- {doc}")
    print(f"  Price: ${metadata['price']}, Category: {metadata['category']}")

# Example 5: Get all documents in a category (without semantic search)
print("\n" + "="*60)
print("\n5. Get all sports products:")
results = collection.get(
    where={"category": "sports"}
)

for doc, metadata in zip(results['documents'], results['metadatas']):
    print(f"- {doc}")
    print(f"  Price: ${metadata['price']}")

print("\n" + "="*60)
print("\nFiltering operators available:")
print("- $eq (equal), $ne (not equal)")
print("- $gt (greater than), $gte (greater than or equal)")
print("- $lt (less than), $lte (less than or equal)")
print("- $and, $or for combining conditions")
