"""
Hybrid Long-Term Memory System

This implements a tiered memory architecture:
- HOT TIER: ChromaDB for recent, frequently accessed memories
- COLD TIER: Parquet files for historical, archived data

This approach scales from thousands to billions of records by:
1. Keeping recent data in fast vector DB (ChromaDB)
2. Archiving old data to efficient columnar storage (Parquet)
3. Routing queries intelligently between tiers
4. Supporting batch processing with Spark (see spark_processor.py)

Use cases:
- Chatbot conversation history
- User interaction tracking
- Document knowledge bases
- Any time-series memory system
"""

import chromadb
import pandas as pd
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import json


class HybridMemorySystem:
    """
    A hybrid memory system with hot (ChromaDB) and cold (Parquet) tiers.
    """

    def __init__(
        self,
        hot_db_path: str = "memory_hot",
        cold_storage_path: str = "memory_cold",
        hot_tier_days: int = 30,
        collection_name: str = "memories"
    ):
        """
        Initialize the hybrid memory system.

        Args:
            hot_db_path: Directory for ChromaDB (hot tier)
            cold_storage_path: Directory for Parquet files (cold tier)
            hot_tier_days: Number of days to keep in hot tier
            collection_name: Name of the ChromaDB collection
        """
        self.hot_db_path = hot_db_path
        self.cold_storage_path = cold_storage_path
        self.hot_tier_days = hot_tier_days
        self.collection_name = collection_name

        # Create directories if they don't exist
        os.makedirs(hot_db_path, exist_ok=True)
        os.makedirs(cold_storage_path, exist_ok=True)

        # Initialize ChromaDB client (hot tier)
        self.client = chromadb.PersistentClient(path=hot_db_path)

        # Get or create collection
        self.hot_collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "Hot tier - recent memories"}
        )

        print(f"[INIT] Hybrid Memory System initialized")
        print(f"   Hot tier: {hot_db_path} ({self.hot_collection.count()} items)")
        print(f"   Cold tier: {cold_storage_path}")
        print(f"   Hot tier threshold: {hot_tier_days} days")

    def add_memory(
        self,
        memory_id: str,
        text: str,
        metadata: Optional[Dict] = None,
        timestamp: Optional[datetime] = None
    ):
        """
        Add a new memory to the hot tier.

        Args:
            memory_id: Unique identifier for the memory
            text: The memory content (will be embedded)
            metadata: Optional metadata dictionary
            timestamp: Optional timestamp (defaults to now)
        """
        if timestamp is None:
            timestamp = datetime.now()

        # Prepare metadata
        if metadata is None:
            metadata = {}

        metadata['timestamp'] = timestamp.isoformat()
        metadata['tier'] = 'hot'

        # Add to hot tier
        self.hot_collection.add(
            documents=[text],
            metadatas=[metadata],
            ids=[memory_id]
        )

        print(f"[OK] Added memory '{memory_id}' to hot tier")

    def query_memory(
        self,
        query: str,
        n_results: int = 5,
        include_cold: bool = True,
        where: Optional[Dict] = None
    ) -> Dict:
        """
        Query across both hot and cold tiers.

        Args:
            query: The search query
            n_results: Number of results to return
            include_cold: Whether to search cold tier
            where: Optional metadata filter

        Returns:
            Dictionary with results from both tiers
        """
        results = {
            'hot': None,
            'cold': None,
            'combined': []
        }

        # Query hot tier (ChromaDB)
        print(f"\n[QUERY] Querying hot tier for: '{query}'")
        hot_results = self.hot_collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where
        )
        results['hot'] = hot_results

        # Add hot results to combined
        if hot_results['documents'][0]:
            for i, (doc, metadata, distance) in enumerate(zip(
                hot_results['documents'][0],
                hot_results['metadatas'][0],
                hot_results['distances'][0]
            )):
                results['combined'].append({
                    'text': doc,
                    'metadata': metadata,
                    'distance': distance,
                    'tier': 'hot',
                    'rank': i + 1
                })

        # Query cold tier if requested
        if include_cold:
            cold_results = self._query_cold_tier(query, n_results)
            results['cold'] = cold_results
            results['combined'].extend(cold_results)

        # Sort combined results by distance
        results['combined'].sort(key=lambda x: x['distance'])

        return results

    def _query_cold_tier(self, query: str, n_results: int) -> List[Dict]:
        """
        Query the cold tier (Parquet files).

        Note: This is a simplified implementation. For production,
        you would use Spark for distributed querying.
        """
        print(f"[COLD] Querying cold tier...")

        cold_results = []
        parquet_files = [f for f in os.listdir(self.cold_storage_path) if f.endswith('.parquet')]

        if not parquet_files:
            print("   No cold tier data found")
            return cold_results

        # For demo: simple keyword matching in parquet files
        # In production: use Spark with proper embedding similarity
        for parquet_file in parquet_files:
            file_path = os.path.join(self.cold_storage_path, parquet_file)
            df = pd.read_parquet(file_path)

            # Simple text search (production would use embeddings)
            query_lower = query.lower()
            matches = df[df['text'].str.lower().str.contains(query_lower, na=False)]

            for _, row in matches.head(n_results).iterrows():
                cold_results.append({
                    'text': row['text'],
                    'metadata': json.loads(row['metadata']) if 'metadata' in row else {},
                    'distance': 0.5,  # Placeholder - would be computed from embeddings
                    'tier': 'cold',
                    'rank': len(cold_results) + 1
                })

        print(f"   Found {len(cold_results)} results in cold tier")
        return cold_results

    def archive_old_memories(self, dry_run: bool = False):
        """
        Move old memories from hot tier to cold tier (Parquet).

        Args:
            dry_run: If True, only show what would be archived
        """
        print(f"\n[ARCHIVE] Archiving memories older than {self.hot_tier_days} days...")

        # Calculate cutoff date
        cutoff_date = datetime.now() - timedelta(days=self.hot_tier_days)
        cutoff_str = cutoff_date.isoformat()

        # Get all memories from hot tier
        all_memories = self.hot_collection.get()

        # Find memories to archive
        to_archive = []
        for i, (doc_id, doc, metadata) in enumerate(zip(
            all_memories['ids'],
            all_memories['documents'],
            all_memories['metadatas']
        )):
            timestamp_str = metadata.get('timestamp', datetime.now().isoformat())
            if timestamp_str < cutoff_str:
                to_archive.append({
                    'id': doc_id,
                    'text': doc,
                    'metadata': json.dumps(metadata),
                    'timestamp': timestamp_str
                })

        if not to_archive:
            print("   No memories to archive")
            return

        print(f"   Found {len(to_archive)} memories to archive")

        if dry_run:
            print("   DRY RUN - not actually archiving")
            for item in to_archive[:5]:
                print(f"   - Would archive: {item['id']}")
            return

        # Save to Parquet
        df = pd.DataFrame(to_archive)
        archive_filename = f"archive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.parquet"
        archive_path = os.path.join(self.cold_storage_path, archive_filename)
        df.to_parquet(archive_path, index=False)

        print(f"   [OK] Archived to: {archive_filename}")

        # Remove from hot tier
        ids_to_remove = [item['id'] for item in to_archive]
        self.hot_collection.delete(ids=ids_to_remove)

        print(f"   [OK] Removed {len(ids_to_remove)} items from hot tier")
        print(f"   Hot tier now has: {self.hot_collection.count()} items")

    def get_stats(self) -> Dict:
        """Get statistics about the memory system."""
        hot_count = self.hot_collection.count()

        # Count cold tier items
        cold_count = 0
        parquet_files = [f for f in os.listdir(self.cold_storage_path) if f.endswith('.parquet')]
        for parquet_file in parquet_files:
            file_path = os.path.join(self.cold_storage_path, parquet_file)
            df = pd.read_parquet(file_path)
            cold_count += len(df)

        return {
            'hot_tier_count': hot_count,
            'cold_tier_count': cold_count,
            'total_memories': hot_count + cold_count,
            'cold_tier_files': len(parquet_files),
            'hot_tier_threshold_days': self.hot_tier_days
        }

    def print_stats(self):
        """Print system statistics."""
        stats = self.get_stats()
        print("\n" + "="*60)
        print("MEMORY SYSTEM STATISTICS")
        print("="*60)
        print(f"Hot tier (ChromaDB):  {stats['hot_tier_count']:,} memories")
        print(f"Cold tier (Parquet):  {stats['cold_tier_count']:,} memories")
        print(f"                      ({stats['cold_tier_files']} files)")
        print(f"Total memories:       {stats['total_memories']:,}")
        print(f"Hot tier threshold:   {stats['hot_tier_threshold_days']} days")
        print("="*60)


# Demo usage
if __name__ == "__main__":
    # Initialize the hybrid memory system
    memory = HybridMemorySystem(
        hot_tier_days=7  # Keep last 7 days in hot tier
    )

    # Add some sample memories with different timestamps
    print("\n[ADD] Adding sample memories...")

    # Recent memories (hot tier)
    memory.add_memory(
        "mem_1",
        "User asked about Python programming basics",
        {"category": "programming", "user_id": "user123"},
        timestamp=datetime.now()
    )

    memory.add_memory(
        "mem_2",
        "Discussed machine learning model training strategies",
        {"category": "AI", "user_id": "user123"},
        timestamp=datetime.now() - timedelta(days=2)
    )

    # Older memories (will be archived)
    memory.add_memory(
        "mem_3",
        "Conversation about vector databases and embeddings",
        {"category": "database", "user_id": "user123"},
        timestamp=datetime.now() - timedelta(days=10)
    )

    memory.add_memory(
        "mem_4",
        "User wanted to learn about natural language processing",
        {"category": "AI", "user_id": "user123"},
        timestamp=datetime.now() - timedelta(days=15)
    )

    # Show current stats
    memory.print_stats()

    # Query memories
    print("\n" + "="*60)
    print("QUERYING MEMORIES")
    print("="*60)

    results = memory.query_memory("tell me about artificial intelligence", n_results=3)

    print("\nTop results:")
    for i, result in enumerate(results['combined'][:3], 1):
        print(f"\n{i}. [{result['tier'].upper()}] {result['text']}")
        print(f"   Distance: {result['distance']:.4f}")
        print(f"   Category: {result['metadata'].get('category', 'N/A')}")

    # Archive old memories
    print("\n" + "="*60)
    memory.archive_old_memories(dry_run=False)

    # Show stats after archiving
    memory.print_stats()

    # Query again to show hybrid search
    print("\n" + "="*60)
    print("QUERYING AFTER ARCHIVING (Hybrid Search)")
    print("="*60)

    results = memory.query_memory("vector databases", n_results=5, include_cold=True)

    print("\nResults from both tiers:")
    for i, result in enumerate(results['combined'], 1):
        print(f"\n{i}. [{result['tier'].upper()}] {result['text'][:60]}...")
        print(f"   Distance: {result['distance']:.4f}")
