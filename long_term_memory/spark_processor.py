"""
Spark Integration for Large-Scale Cold Tier Processing

This module demonstrates using Apache Spark to process billions
of records in the cold tier (Parquet files).

Use cases:
- Batch processing of historical memories
- Generating embeddings for archived data
- Analytics and aggregations across large datasets
- ETL pipelines for data migration

Requirements:
    pip install pyspark==3.5.0

Note: This is a learning example. For production with billions of records:
- Use a distributed Spark cluster (not local mode)
- Consider using Spark on cloud (AWS EMR, Databricks, Google Dataproc)
- Optimize partition sizes and parallelism
"""

from typing import List, Dict, Optional
import pandas as pd
from datetime import datetime
import os

try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, udf, current_timestamp
    from pyspark.sql.types import StringType, StructType, StructField, FloatType, ArrayType
    SPARK_AVAILABLE = True
except ImportError:
    SPARK_AVAILABLE = False
    print("⚠️  PySpark not installed. Install with: pip install pyspark==3.5.0")


class SparkColdTierProcessor:
    """
    Process cold tier data at scale using Apache Spark.
    """

    def __init__(self, cold_storage_path: str = "memory_cold"):
        """
        Initialize Spark processor.

        Args:
            cold_storage_path: Path to Parquet files
        """
        if not SPARK_AVAILABLE:
            raise ImportError("PySpark is required for this module")

        self.cold_storage_path = cold_storage_path

        # Initialize Spark session
        self.spark = SparkSession.builder \
            .appName("MemoryColdTierProcessor") \
            .config("spark.driver.memory", "4g") \
            .config("spark.executor.memory", "4g") \
            .getOrCreate()

        print(f"✓ Spark session initialized")
        print(f"   Spark version: {self.spark.version}")
        print(f"   Cold storage: {cold_storage_path}")

    def read_cold_tier(self):
        """
        Read all Parquet files from cold tier into a Spark DataFrame.

        Returns:
            Spark DataFrame with all cold tier data
        """
        parquet_path = os.path.join(self.cold_storage_path, "*.parquet")

        if not os.path.exists(self.cold_storage_path):
            print(f"⚠️  Cold storage path doesn't exist: {self.cold_storage_path}")
            return None

        # Check if there are any parquet files
        parquet_files = [f for f in os.listdir(self.cold_storage_path) if f.endswith('.parquet')]
        if not parquet_files:
            print(f"⚠️  No Parquet files found in {self.cold_storage_path}")
            return None

        print(f"📖 Reading {len(parquet_files)} Parquet files...")

        df = self.spark.read.parquet(parquet_path)

        print(f"✓ Loaded {df.count():,} records")
        print(f"   Schema:")
        df.printSchema()

        return df

    def analyze_cold_tier(self):
        """
        Perform analytics on cold tier data.

        This demonstrates the kind of batch analytics you'd run
        on billions of historical records.
        """
        df = self.read_cold_tier()

        if df is None:
            return

        print("\n" + "="*60)
        print("COLD TIER ANALYTICS")
        print("="*60)

        # Total records
        total = df.count()
        print(f"\nTotal records: {total:,}")

        # Show sample data
        print("\nSample records:")
        df.select("id", "text", "timestamp").show(5, truncate=50)

        # Note: In production with metadata as JSON string, you'd parse it
        # For demo purposes, showing what you could analyze:
        print("\nPotential analytics (requires parsed metadata):")
        print("- Distribution by category")
        print("- Time series patterns")
        print("- User activity patterns")
        print("- Topic clustering")
        print("- Frequently accessed memories")

        return df

    def search_keywords_batch(self, keywords: List[str], output_path: str = "search_results"):
        """
        Batch keyword search across cold tier.

        In production, you'd generate embeddings and do similarity search.
        This is a simple demo of batch processing.

        Args:
            keywords: List of keywords to search for
            output_path: Where to save results
        """
        df = self.read_cold_tier()

        if df is None:
            return

        print(f"\n🔍 Batch searching for keywords: {keywords}")

        # Create filter for keywords
        # In production: use embeddings and vector similarity
        filter_expr = None
        for keyword in keywords:
            condition = col("text").contains(keyword)
            filter_expr = condition if filter_expr is None else filter_expr | condition

        # Apply filter
        results = df.filter(filter_expr)

        count = results.count()
        print(f"✓ Found {count:,} matching records")

        if count > 0:
            # Save results
            results.write.mode("overwrite").parquet(output_path)
            print(f"✓ Results saved to: {output_path}")

            # Show sample
            print("\nSample results:")
            results.select("id", "text", "timestamp").show(10, truncate=60)

        return results

    def aggregate_by_time(self, time_window: str = "day"):
        """
        Aggregate memories by time window.

        Demonstrates time-series aggregation at scale.

        Args:
            time_window: 'day', 'week', or 'month'
        """
        df = self.read_cold_tier()

        if df is None:
            return

        print(f"\n📊 Aggregating by {time_window}...")

        # Convert timestamp string to date
        from pyspark.sql.functions import to_date, date_trunc

        df_with_date = df.withColumn("date", to_date(col("timestamp")))

        # Aggregate
        if time_window == "day":
            aggregated = df_with_date.groupBy("date").count()
        elif time_window == "week":
            df_with_date = df_with_date.withColumn("week", date_trunc("week", col("date")))
            aggregated = df_with_date.groupBy("week").count()
        else:  # month
            df_with_date = df_with_date.withColumn("month", date_trunc("month", col("date")))
            aggregated = df_with_date.groupBy("month").count()

        print(f"✓ Aggregation complete")
        aggregated.orderBy(time_window if time_window != "day" else "date").show(20)

        return aggregated

    def simulate_embedding_generation(self, sample_size: int = 100):
        """
        Simulate generating embeddings for cold tier data.

        In production:
        - Use sentence-transformers or OpenAI API
        - Distribute across cluster
        - Process in batches
        - Save embeddings back to Parquet or vector DB

        Args:
            sample_size: Number of records to process (for demo)
        """
        df = self.read_cold_tier()

        if df is None:
            return

        print(f"\n🔮 Simulating embedding generation for {sample_size} records...")
        print("(In production, use sentence-transformers or OpenAI API)")

        # Take sample
        sample_df = df.limit(sample_size)

        # Simulate embedding generation (normally you'd use a real model)
        @udf(ArrayType(FloatType()))
        def generate_fake_embedding(text):
            # This is just a placeholder
            # In production: use sentence_transformers or OpenAI
            return [0.1] * 384  # Typical embedding size

        # Add embedding column
        with_embeddings = sample_df.withColumn("embedding", generate_fake_embedding(col("text")))

        print("✓ Embeddings generated (simulated)")
        print(f"   Records processed: {sample_size}")
        print(f"   Embedding dimension: 384")

        # In production, you'd save these embeddings:
        # Option 1: Save to Parquet with embeddings
        # Option 2: Bulk load into distributed vector DB (Milvus, Weaviate)
        # Option 3: Hybrid - keep in Parquet for archival, load hot subset to vector DB

        return with_embeddings

    def export_to_vector_db_format(self, output_path: str = "vector_db_export"):
        """
        Export cold tier data in format suitable for bulk loading to vector DB.

        This demonstrates preparing data for migration to a distributed
        vector database like Milvus or Weaviate.
        """
        df = self.read_cold_tier()

        if df is None:
            return

        print(f"\n📤 Exporting to vector DB format...")

        # In production:
        # 1. Generate embeddings
        # 2. Format for target vector DB
        # 3. Export in batches
        # 4. Bulk load to distributed vector DB

        # For demo, just save in organized format
        df.write.mode("overwrite").partitionBy("timestamp").parquet(output_path)

        print(f"✓ Exported to: {output_path}")
        print("   Next steps: Bulk load to Milvus/Weaviate/Pinecone")

    def cleanup(self):
        """Stop Spark session."""
        self.spark.stop()
        print("✓ Spark session stopped")


# Demo usage
if __name__ == "__main__":
    if not SPARK_AVAILABLE:
        print("\n❌ Please install PySpark to run this example:")
        print("   pip install pyspark==3.5.0")
        exit(1)

    print("="*60)
    print("SPARK COLD TIER PROCESSOR - DEMO")
    print("="*60)

    # Initialize processor
    processor = SparkColdTierProcessor()

    # Read and analyze cold tier
    processor.analyze_cold_tier()

    # Batch keyword search
    processor.search_keywords_batch(
        keywords=["programming", "database", "machine learning"]
    )

    # Time-based aggregation
    processor.aggregate_by_time(time_window="day")

    # Simulate embedding generation
    processor.simulate_embedding_generation(sample_size=10)

    # Cleanup
    processor.cleanup()

    print("\n" + "="*60)
    print("SCALING TO BILLIONS OF RECORDS")
    print("="*60)
    print("""
For production with billions of records:

1. Use distributed Spark cluster
   - AWS EMR, Databricks, or Google Dataproc
   - 10-100+ worker nodes

2. Optimize Parquet files
   - Partition by date/user/category
   - Optimize file sizes (128MB-1GB per file)
   - Use compression (snappy or zstd)

3. Distributed vector database
   - Milvus (open source, billions of vectors)
   - Weaviate (with multi-tenancy)
   - Pinecone (managed service)

4. Hybrid architecture
   - Spark for batch processing & ETL
   - Vector DB for real-time similarity search
   - Tiered storage (hot/warm/cold)

5. Cost optimization
   - Use spot instances for batch jobs
   - Archive to S3/GCS (cheap storage)
   - Cache frequently accessed data
""")
