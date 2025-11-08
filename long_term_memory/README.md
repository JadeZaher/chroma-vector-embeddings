# Long-Term Memory System with Hybrid Architecture

A scalable memory system that combines ChromaDB (hot tier) with Parquet storage (cold tier) and optional Spark processing for large-scale applications.

## Architecture Overview

```
┌─────────────────────────────────────┐
│         User Queries / Data          │
└────────────────┬────────────────────┘
                 │
                 ▼
┌────────────────────────────────────┐
│      Application Layer              │
│  - Query routing                    │
│  - Memory management                │
└─────┬──────────────────┬───────────┘
      │                  │
      ▼                  ▼
┌──────────┐      ┌──────────────┐
│ Hot Tier │      │  Cold Tier   │
│ ChromaDB │      │  Parquet     │
│          │      │              │
│ Recent   │──┐   │ Historical   │
│ Data     │  │   │ Archive      │
│ (30 days)│  │   │ (Older data) │
└──────────┘  │   └──────────────┘
              │          ▲
              │          │
              │   ┌──────┴──────┐
              └──>│ Spark ETL   │
                  │ (Optional)  │
                  └─────────────┘
```

## Files

### `hybrid_memory.py` - Core System
The main hybrid memory implementation with:
- Hot tier management (ChromaDB)
- Cold tier management (Parquet files)
- Intelligent query routing
- Automatic archiving of old data
- Statistics and monitoring

**Quick start:**
```python
from hybrid_memory import HybridMemorySystem

memory = HybridMemorySystem(hot_tier_days=30)
memory.add_memory("id1", "Some memory text", {"category": "test"})
results = memory.query_memory("search query", n_results=5)
```

### `chatbot_memory_demo.py` - Practical Example
A complete chatbot implementation showing:
- Conversation storage and retrieval
- Context-aware responses
- User-specific memory
- Hybrid search across tiers

**Run the demo:**
```bash
python chatbot_memory_demo.py
```

### `spark_processor.py` - Large-Scale Processing
Apache Spark integration for billions of records:
- Batch processing of cold tier
- Distributed analytics
- Embedding generation at scale
- Export to distributed vector DBs

**Requirements:**
```bash
pip install pyspark==3.5.0
```

**Run the demo:**
```bash
python spark_processor.py
```

## Key Concepts

### Hot Tier (ChromaDB)
- **Purpose**: Fast access to recent data
- **Storage**: Vector embeddings in memory/disk
- **Query time**: Milliseconds
- **Size**: Millions of vectors
- **Use for**: Last 30-90 days of data

### Cold Tier (Parquet)
- **Purpose**: Archived historical data
- **Storage**: Columnar format on disk/S3
- **Query time**: Seconds (with Spark: parallelized)
- **Size**: Billions of records
- **Use for**: Historical data, analytics, compliance

### Archiving Process
```python
# Automatically moves old data from hot to cold
memory.archive_old_memories()
```

1. Identifies memories older than threshold
2. Saves to Parquet files
3. Removes from hot tier
4. Cold tier remains queryable

## Scaling Strategy

### Small Scale (< 1M memories)
```
✓ Use ChromaDB only
✓ Single machine
✓ No cold tier needed
```

### Medium Scale (1M - 100M memories)
```
✓ Hybrid architecture (this implementation)
✓ ChromaDB for hot tier
✓ Parquet for cold tier
✓ Single machine or small cluster
```

### Large Scale (100M - Billions)
```
✓ Hybrid architecture with upgrades:
  - Replace ChromaDB with Milvus/Weaviate
  - Use Spark cluster for cold tier processing
  - Distributed storage (S3, HDFS)
  - Sharding and partitioning strategies
  - Caching layer (Redis)
```

## Example Use Cases

### 1. Chatbot Conversation History
```python
from chatbot_memory_demo import ChatbotWithMemory

bot = ChatbotWithMemory()
bot.remember("user123", "What is Python?", "Python is a programming language...")
context = bot.recall("user123", "programming", n_results=5)
```

### 2. Document Knowledge Base
```python
memory = HybridMemorySystem(collection_name="documents")
memory.add_memory("doc1", "Document content...", {"type": "report", "year": 2024})
results = memory.query_memory("quarterly report", n_results=10)
```

### 3. User Activity Tracking
```python
memory = HybridMemorySystem(collection_name="user_activity", hot_tier_days=7)
memory.add_memory("activity1", "User viewed product page", {"user": "123", "product": "abc"})
```

## Performance Characteristics

### Query Performance
| Tier | Latency | Throughput | Cost |
|------|---------|------------|------|
| Hot (ChromaDB) | 1-50ms | High | $$$ |
| Cold (Parquet, no Spark) | 100-1000ms | Medium | $ |
| Cold (Parquet + Spark) | 1-10s (batch) | Very High | $$ |

### Storage Costs (per TB/month)
- Hot tier (in-memory): ~$100-500
- Cold tier (SSD): ~$20-50
- Cold tier (S3): ~$2-5

## Migration to Production Scale

### When to Upgrade Components

**ChromaDB → Milvus/Weaviate:**
- \> 10M vectors in hot tier
- Need for horizontal scaling
- Multi-tenancy requirements
- High QPS requirements (>1000/sec)

**Local Parquet → Spark:**
- \> 100M records in cold tier
- Need distributed processing
- Complex analytics requirements
- Multi-hour processing times

**Single Machine → Cluster:**
- CPU/memory constraints
- Need for high availability
- Geographic distribution
- Cost optimization with spot instances

## Production Checklist

- [ ] Set appropriate hot tier threshold (hot_tier_days)
- [ ] Implement scheduled archiving (cron job)
- [ ] Add monitoring and alerting
- [ ] Set up backup strategy
- [ ] Implement rate limiting
- [ ] Add authentication/authorization
- [ ] Optimize partition sizes
- [ ] Configure data retention policies
- [ ] Set up logging
- [ ] Load testing and benchmarking

## Advanced Topics

### Custom Embedding Models
```python
# Modify hybrid_memory.py to use custom embeddings
collection = client.create_collection(
    name="memories",
    embedding_function=custom_embedding_function
)
```

### Partitioning Strategies
```python
# Partition cold tier by date for efficient queries
# In Spark:
df.write.partitionBy("year", "month").parquet("cold_tier/")
```

### Caching Layer
```python
# Add Redis for frequently accessed data
import redis
cache = redis.Redis(host='localhost', port=6379)
```

## Troubleshooting

**Slow queries in hot tier:**
- Reduce hot tier size
- Archive more aggressively
- Consider upgrading to Milvus

**Cold tier growing too large:**
- Implement data retention policies
- Compress older archives
- Move to cheaper storage (S3 Glacier)

**Memory errors:**
- Reduce hot tier threshold
- Add more RAM
- Use distributed vector DB

## Next Steps

1. **Learn the basics**: Run `chatbot_memory_demo.py`
2. **Experiment**: Modify parameters and test with your data
3. **Scale up**: Add Spark when you have > 100M records
4. **Production**: Migrate to Milvus/Weaviate for enterprise scale

## Resources

- [ChromaDB Documentation](https://docs.trychroma.com/)
- [Apache Spark Documentation](https://spark.apache.org/docs/latest/)
- [Milvus (for production scale)](https://milvus.io/)
- [Apache Parquet Format](https://parquet.apache.org/)
