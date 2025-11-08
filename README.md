# ChromaDB Vector Embeddings - Learning Project

A comprehensive learning project demonstrating vector databases with ChromaDB, from basic concepts to production-scale hybrid architectures with Spark integration.

## 🎯 Project Goals

Learn how to build vector database applications that scale from:
- **Small**: Thousands of records (basic examples)
- **Medium**: Millions of records (hybrid architecture)
- **Large**: Billions of records (Spark + distributed systems)

## 📁 Project Structure

```
chroma-vector-embeddings/
├── basic_examples/          # Start here - learn ChromaDB basics
│   ├── example_1_basic.py           # In-memory vector DB
│   ├── example_2_collections.py     # Collections & metadata
│   ├── example_3_filtering.py       # Advanced filtering
│   ├── example_4_persistent.py      # Persistent storage
│   └── README.md
│
├── long_term_memory/        # Production-ready hybrid system
│   ├── hybrid_memory.py             # Hot + Cold tier architecture
│   ├── chatbot_memory_demo.py       # Practical chatbot example
│   ├── spark_processor.py           # Spark integration (billions of records)
│   └── README.md
│
├── requirements.txt         # Python dependencies
├── ARCHITECTURE.md          # Detailed architecture documentation
└── README.md               # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to this directory
cd chroma-vector-embeddings

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: Install Spark for large-scale examples
pip install pyspark==3.5.0
```

### 2. Start with Basic Examples

```bash
cd basic_examples

# Run examples in order
python example_1_basic.py           # Learn the basics
python example_2_collections.py     # Understand collections
python example_3_filtering.py       # Master filtering
python example_4_persistent.py      # Persistence (run multiple times!)
```

### 3. Explore Long-Term Memory

```bash
cd long_term_memory

# Run the chatbot demo
python chatbot_memory_demo.py

# Try Spark processing (requires pyspark)
python spark_processor.py
```

## 📚 Learning Path

### Level 1: Basics (Start Here)
**Directory**: `basic_examples/`

Learn core vector database concepts:
- ✅ What are embeddings?
- ✅ Semantic similarity search
- ✅ Adding and querying documents
- ✅ Metadata filtering
- ✅ Persistent storage

**Time**: 1-2 hours
**Prerequisites**: Basic Python

### Level 2: Production Patterns
**Directory**: `long_term_memory/`

Build scalable memory systems:
- ✅ Hot/cold tier architecture
- ✅ Query routing strategies
- ✅ Automatic data archiving
- ✅ Real-world chatbot example

**Time**: 2-4 hours
**Prerequisites**: Complete Level 1

### Level 3: Large-Scale Processing
**File**: `long_term_memory/spark_processor.py`

Handle billions of records:
- ✅ Distributed processing with Spark
- ✅ Batch embedding generation
- ✅ Analytics at scale
- ✅ Migration to distributed vector DBs

**Time**: 2-4 hours
**Prerequisites**: Complete Level 2, install PySpark

## 🏗️ Architecture Overview

### Small Scale (< 1M records)
```
┌─────────────┐
│  ChromaDB   │  ← Simple, all-in-one
│  (In-Memory)│
└─────────────┘
```
**Use**: Learning, prototypes, small apps

### Medium Scale (1M - 100M records)
```
┌──────────┐      ┌──────────┐
│ ChromaDB │      │ Parquet  │
│  (Hot)   │──>───│  (Cold)  │
│ Recent   │ Auto │ Archive  │
│ 30 days  │ Move │ History  │
└──────────┘      └──────────┘
```
**Use**: Production apps, this project's focus

### Large Scale (100M+ records)
```
┌──────────┐   ┌──────────┐   ┌─────────┐
│ Milvus/  │   │  Parquet │   │  Spark  │
│ Weaviate │<──┤   + S3   │<──│ Cluster │
│          │   │          │   │   ETL   │
└──────────┘   └──────────┘   └─────────┘
    ↑                              ↓
    └──────── Bulk Load ───────────┘
```
**Use**: Enterprise, billions of vectors

## 💡 Key Concepts

### Vector Embeddings
Text/images/audio converted to numbers that capture meaning:
```python
"cat" → [0.2, 0.8, 0.1, ...]  # 384-1536 dimensions
"dog" → [0.3, 0.7, 0.2, ...]  # Similar vectors = similar meaning
```

### Semantic Search
Find by meaning, not keywords:
```python
Query: "feline pets"
Results: "cats are great companions" ✓ (no keyword match, but semantically similar)
```

### Hot vs Cold Tier

| Aspect | Hot Tier | Cold Tier |
|--------|----------|-----------|
| Storage | Vector DB (ChromaDB/Milvus) | Parquet files |
| Speed | Milliseconds | Seconds |
| Cost | $$$ | $ |
| Size | Millions | Billions |
| Use | Recent, frequent access | Historical, analytics |

## 🎓 Use Cases Demonstrated

### 1. Chatbot with Memory (`chatbot_memory_demo.py`)
```python
bot = ChatbotWithMemory()
bot.remember("user123", "I love Python", "Great choice!")
context = bot.recall("user123", "programming")
# Retrieves relevant past conversations
```

### 2. Document Search (`example_2_collections.py`)
```python
collection.add(documents=["Article 1...", "Article 2..."])
results = collection.query(query_texts=["machine learning"])
# Find semantically similar documents
```

### 3. Product Catalog (`example_3_filtering.py`)
```python
results = collection.query(
    query_texts=["electronics"],
    where={"price": {"$lt": 100}, "in_stock": True}
)
# Combine semantic search + filters
```

## 🔧 Technologies Used

- **ChromaDB**: Vector database (learning & hot tier)
- **Apache Parquet**: Columnar storage format (cold tier)
- **Apache Spark**: Distributed processing (billions of records)
- **Pandas**: Data manipulation
- **Sentence Transformers**: Generate embeddings

## 📊 Performance Expectations

### Basic Examples (ChromaDB only)
- **Size**: Up to 10M vectors
- **Query time**: 10-100ms
- **Setup**: Single machine
- **Cost**: Free / minimal

### Hybrid Architecture
- **Size**: Up to 100M+ vectors
- **Query time**:
  - Hot tier: 10-100ms
  - Cold tier: 1-5s
- **Setup**: Single machine → small cluster
- **Cost**: $10-100/month (depending on scale)

### Spark Processing
- **Size**: Billions of records
- **Processing time**: Minutes to hours (distributed)
- **Setup**: Cluster (EMR, Databricks, etc.)
- **Cost**: $100-1000+/month (depending on usage)

## 🚦 When to Use What

### Use ChromaDB Alone When:
- ✅ Learning vector databases
- ✅ Prototyping
- ✅ < 10M vectors
- ✅ Single machine is sufficient

### Use Hybrid Architecture When:
- ✅ Production application
- ✅ 10M - 100M vectors
- ✅ Need historical data
- ✅ Cost optimization important

### Add Spark When:
- ✅ > 100M records
- ✅ Complex ETL pipelines
- ✅ Batch processing needed
- ✅ Analytics across all data

### Migrate to Distributed Vector DB When:
- ✅ > 100M vectors in hot tier
- ✅ High QPS (>1000/sec)
- ✅ Need horizontal scaling
- ✅ Multi-tenancy required

## 🎯 Next Steps After This Project

1. **Integrate with LLMs**
   - Add OpenAI/Anthropic API
   - Use retrieved context in prompts
   - Build RAG (Retrieval Augmented Generation) systems

2. **Scale to Production**
   - Deploy to cloud (AWS/GCP/Azure)
   - Add monitoring (Prometheus, Grafana)
   - Implement CI/CD

3. **Explore Distributed Vector DBs**
   - Try Milvus (open source)
   - Test Pinecone (managed)
   - Compare Weaviate

4. **Advanced Features**
   - Multi-modal embeddings (text + images)
   - Fine-tuned embedding models
   - Hybrid search (semantic + keyword)

## 🐛 Troubleshooting

### ChromaDB Issues
```python
# Clear database and start fresh
import shutil
shutil.rmtree("chroma_data")  # Be careful!
```

### Memory Errors
- Reduce `hot_tier_days` to keep less in memory
- Archive more frequently
- Use persistent storage instead of in-memory

### Slow Queries
- Reduce `n_results`
- Add more specific metadata filters
- Consider indexing strategies

## 📖 Additional Resources

### Documentation
- [ChromaDB Docs](https://docs.trychroma.com/)
- [Spark Documentation](https://spark.apache.org/docs/latest/)
- [Parquet Format](https://parquet.apache.org/)

### Learning Materials
- [Understanding Vector Embeddings](https://www.pinecone.io/learn/vector-embeddings/)
- [Sentence Transformers](https://www.sbert.net/)
- [Building LLM Applications](https://www.deeplearning.ai/)

### Production Vector Databases
- [Milvus](https://milvus.io/) - Open source, billions of vectors
- [Weaviate](https://weaviate.io/) - GraphQL interface
- [Pinecone](https://www.pinecone.io/) - Managed service
- [Qdrant](https://qdrant.tech/) - Rust-based, efficient

## 🤝 Contributing

This is a learning project. Feel free to:
- Experiment with different parameters
- Add new examples
- Optimize performance
- Share improvements

## 📝 Notes

### Why This Stack?

**ChromaDB**:
- Simple to learn
- Great for prototyping
- Good documentation
- Active community

**Parquet**:
- Industry standard
- Excellent compression
- Columnar efficiency
- Works with all tools (Spark, Pandas, DuckDB)

**Spark**:
- De facto standard for big data
- Mature ecosystem
- Works everywhere (AWS EMR, Databricks, etc.)
- Skills transfer to other projects

### Design Decisions

This project prioritizes **learning and scalability**:
- Start simple (basic examples)
- Add complexity gradually (hybrid architecture)
- Show production patterns (Spark integration)
- Provide clear migration path

## 📄 License

This project is for educational purposes. Use freely and modify as needed.

---

**Ready to start?** → Go to `basic_examples/` and run `example_1_basic.py`

**Questions?** → Check the README in each folder for detailed explanations
