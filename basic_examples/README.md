# Basic ChromaDB Examples

Simple, practical examples demonstrating core ChromaDB functionality.

## Examples

### 1. Basic Usage (`example_1_basic.py`)
- In-memory vector database
- Adding documents
- Semantic similarity search
- Understanding distance metrics

**Run:** `python example_1_basic.py`

### 2. Collections with Metadata (`example_2_collections.py`)
- Creating collections
- Adding custom metadata to documents
- Querying with metadata
- Retrieving specific documents by ID

**Run:** `python example_2_collections.py`

### 3. Metadata Filtering (`example_3_filtering.py`)
- Filtering by exact matches
- Range queries (price < $50)
- Complex filters with AND/OR
- Available operators: $eq, $ne, $gt, $gte, $lt, $lte

**Run:** `python example_3_filtering.py`

### 4. Persistent Database (`example_4_persistent.py`)
- Data saved to disk
- Survives script restarts
- Incremental data addition
- Avoiding duplicates

**Run multiple times:** `python example_4_persistent.py`

## Quick Start

```bash
# Install dependencies
pip install -r ../requirements.txt

# Run any example
python example_1_basic.py
```

## Key Concepts

**Vector Embeddings**: Text converted to numerical vectors that capture semantic meaning

**Similarity Search**: Find documents based on meaning, not keywords

**Metadata**: Structured data attached to documents for filtering

**Persistence**: Save your vector database to disk for reuse
