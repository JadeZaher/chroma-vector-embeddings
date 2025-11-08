"""
Comprehensive End-to-End Example: Personal Knowledge Assistant

This example demonstrates a complete, production-ready implementation
of a personal knowledge assistant that:

1. Stores documents, notes, and conversations
2. Retrieves relevant context using semantic search
3. Automatically archives old data to Parquet
4. Scales from personal use to enterprise level
5. Shows integration with different data types

Use case: A personal assistant that remembers everything you tell it,
organized by categories, and can retrieve relevant information on demand.

"""

from hybrid_memory import HybridMemorySystem
from datetime import datetime, timedelta
import random


class PersonalKnowledgeAssistant:
    """
    A comprehensive knowledge assistant with categorized memory.
    """

    def __init__(self, name: str = "KnowledgeBot"):
        """
        Initialize the assistant.

        Args:
            name: Name of the assistant
        """
        self.name = name
        self.memory = HybridMemorySystem(
            hot_db_path="knowledge_hot",
            cold_storage_path="knowledge_cold",
            hot_tier_days=14,  # 2 weeks in hot tier
            collection_name="knowledge_base"
        )

        # Category definitions
        self.categories = {
            "note": "Personal notes and thoughts",
            "fact": "Facts and information",
            "task": "Tasks and to-dos",
            "conversation": "Conversation history",
            "document": "Document summaries",
            "code": "Code snippets and technical notes"
        }

        self.entry_count = 0
        print(f"\n{'='*60}")
        print(f"{self.name} initialized and ready!")
        print(f"{'='*60}")

    def store(self, category: str, content: str, tags: list = None,
              importance: int = 3, timestamp: datetime = None):
        """
        Store knowledge in the assistant.

        Args:
            category: Category of knowledge (note, fact, task, etc.)
            content: The actual content
            tags: Optional list of tags
            importance: Importance level (1-5, 5 being most important)
            timestamp: When this was created (defaults to now)
        """
        if timestamp is None:
            timestamp = datetime.now()

        if tags is None:
            tags = []

        self.entry_count += 1
        entry_id = f"{category}_{timestamp.strftime('%Y%m%d_%H%M%S')}_{self.entry_count}"

        metadata = {
            "category": category,
            "tags": ",".join(tags) if tags else "",
            "importance": importance,
            "entry_type": category,
            "created": timestamp.isoformat()
        }

        self.memory.add_memory(entry_id, content, metadata, timestamp)
        print(f"[STORED] {category.upper()}: {content[:50]}...")

    def recall(self, query: str, category: str = None, min_importance: int = 1,
               n_results: int = 5):
        """
        Recall knowledge based on query.

        Args:
            query: What to search for
            category: Optional category filter
            min_importance: Minimum importance level
            n_results: Number of results to return

        Returns:
            List of relevant knowledge items
        """
        # Build filter
        where_filter = None
        if category and min_importance > 1:
            # Multiple conditions - use $and
            where_filter = {
                "$and": [
                    {"importance": {"$gte": min_importance}},
                    {"category": category}
                ]
            }
        elif category:
            where_filter = {"category": category}
        elif min_importance > 1:
            where_filter = {"importance": {"$gte": min_importance}}

        print(f"\n[RECALL] Searching for: '{query}'")
        if category:
            print(f"         Category: {category}")
        if min_importance > 1:
            print(f"         Min importance: {min_importance}")

        results = self.memory.query_memory(
            query=query,
            n_results=n_results,
            include_cold=True,
            where=where_filter
        )

        # Format results
        formatted_results = []
        for item in results['combined'][:n_results]:
            formatted_results.append({
                'content': item['text'],
                'category': item['metadata'].get('category', 'unknown'),
                'importance': item['metadata'].get('importance', 0),
                'tags': item['metadata'].get('tags', ''),
                'tier': item['tier'],
                'relevance': 1 - item['distance']
            })

        return formatted_results

    def summarize_by_category(self):
        """Get summary statistics by category."""
        stats = self.memory.get_stats()

        print(f"\n{'='*60}")
        print("KNOWLEDGE BASE SUMMARY")
        print(f"{'='*60}")
        print(f"Total entries: {stats['total_memories']}")
        print(f"  Hot tier:    {stats['hot_tier_count']} (recent)")
        print(f"  Cold tier:   {stats['cold_tier_count']} (archived)")
        print(f"{'='*60}")

    def archive_old_knowledge(self):
        """Archive old entries to cold tier."""
        self.memory.archive_old_memories(dry_run=False)

    def show_recent(self, n: int = 5):
        """Show most recent entries."""
        print(f"\n[RECENT] Last {n} entries:")
        print("="*60)

        # Query for any recent content
        results = self.memory.query_memory(
            query="recent information",
            n_results=n,
            include_cold=False
        )

        for i, item in enumerate(results['combined'][:n], 1):
            category = item['metadata'].get('category', 'unknown')
            importance = item['metadata'].get('importance', 0)
            print(f"\n{i}. [{category.upper()}] Importance: {importance}/5")
            print(f"   {item['text'][:80]}...")


# Demo: Comprehensive Knowledge Assistant
if __name__ == "__main__":
    print("="*60)
    print("PERSONAL KNOWLEDGE ASSISTANT - COMPREHENSIVE DEMO")
    print("="*60)

    # Initialize assistant
    assistant = PersonalKnowledgeAssistant(name="PersonalAI")

    # Simulate storing various types of knowledge
    print(f"\n{'='*60}")
    print("STORING KNOWLEDGE (Different Categories)")
    print(f"{'='*60}\n")

    # Store notes
    assistant.store(
        category="note",
        content="Remember to review the ChromaDB documentation for production deployment tips",
        tags=["todo", "documentation"],
        importance=4,
        timestamp=datetime.now() - timedelta(days=1)
    )

    assistant.store(
        category="note",
        content="Ideas for improving the hybrid memory system: add Redis caching layer",
        tags=["ideas", "architecture"],
        importance=3,
        timestamp=datetime.now() - timedelta(days=2)
    )

    # Store facts
    assistant.store(
        category="fact",
        content="Vector databases use HNSW (Hierarchical Navigable Small World) algorithm for similarity search",
        tags=["vector-db", "algorithms"],
        importance=5,
        timestamp=datetime.now() - timedelta(days=3)
    )

    assistant.store(
        category="fact",
        content="Parquet files provide columnar storage with excellent compression ratios, typically 2-10x better than CSV",
        tags=["parquet", "storage"],
        importance=4,
        timestamp=datetime.now() - timedelta(days=5)
    )

    # Store tasks
    assistant.store(
        category="task",
        content="Implement unit tests for the hybrid memory system",
        tags=["testing", "development"],
        importance=5,
        timestamp=datetime.now()
    )

    assistant.store(
        category="task",
        content="Research distributed vector databases like Milvus and Weaviate",
        tags=["research", "scaling"],
        importance=4,
        timestamp=datetime.now() - timedelta(hours=6)
    )

    # Store code snippets
    assistant.store(
        category="code",
        content="Python snippet for efficient batch insertion: collection.add(documents=batch_docs, ids=batch_ids, metadatas=batch_meta)",
        tags=["python", "chromadb", "optimization"],
        importance=4,
        timestamp=datetime.now() - timedelta(days=4)
    )

    # Store conversations
    assistant.store(
        category="conversation",
        content="Discussed with team: We need to support billions of vectors eventually, so plan migration path to Milvus",
        tags=["meeting", "planning"],
        importance=5,
        timestamp=datetime.now() - timedelta(days=20)
    )

    assistant.store(
        category="conversation",
        content="User feedback: Love the semantic search feature, want to see metadata filtering improved",
        tags=["feedback", "features"],
        importance=4,
        timestamp=datetime.now() - timedelta(days=25)
    )

    # Store documents
    assistant.store(
        category="document",
        content="Research paper summary: Attention Is All You Need - introduces transformer architecture for NLP",
        tags=["ai", "papers", "nlp"],
        importance=5,
        timestamp=datetime.now() - timedelta(days=30)
    )

    # Show summary
    assistant.summarize_by_category()

    # Show recent entries
    assistant.show_recent(n=5)

    # Example 1: Recall facts about vector databases
    print(f"\n{'='*60}")
    print("EXAMPLE 1: Recall facts about vector databases")
    print(f"{'='*60}")

    results = assistant.recall(
        query="vector database algorithms",
        category="fact",
        n_results=3
    )

    for i, result in enumerate(results, 1):
        print(f"\n{i}. [{result['tier'].upper()}] Relevance: {result['relevance']:.2f}")
        print(f"   Importance: {result['importance']}/5")
        print(f"   {result['content']}")

    # Example 2: Find all high-importance tasks
    print(f"\n{'='*60}")
    print("EXAMPLE 2: Find high-importance tasks")
    print(f"{'='*60}")

    results = assistant.recall(
        query="development testing implementation",
        category="task",
        min_importance=4,
        n_results=5
    )

    for i, result in enumerate(results, 1):
        print(f"\n{i}. [{result['category'].upper()}] Priority: {result['importance']}/5")
        print(f"   {result['content']}")

    # Example 3: Search across all categories
    print(f"\n{'='*60}")
    print("EXAMPLE 3: Search across all categories for 'scaling'")
    print(f"{'='*60}")

    results = assistant.recall(
        query="scaling and distributed systems",
        n_results=5
    )

    for i, result in enumerate(results, 1):
        print(f"\n{i}. [{result['category'].upper()}] [{result['tier'].upper()}]")
        print(f"   Relevance: {result['relevance']:.2f} | Importance: {result['importance']}/5")
        print(f"   {result['content'][:100]}...")

    # Archive old entries
    print(f"\n{'='*60}")
    print("ARCHIVING OLD KNOWLEDGE")
    print(f"{'='*60}")

    assistant.archive_old_knowledge()

    # Show final summary
    assistant.summarize_by_category()

    # Example 4: Hybrid search across tiers
    print(f"\n{'='*60}")
    print("EXAMPLE 4: Hybrid search (searches both hot and cold tiers)")
    print(f"{'='*60}")

    results = assistant.recall(
        query="conversations and meetings",
        category="conversation",
        n_results=3
    )

    for i, result in enumerate(results, 1):
        tier_indicator = "[COLD TIER]" if result['tier'] == 'cold' else "[HOT TIER]"
        print(f"\n{i}. {tier_indicator}")
        print(f"   {result['content']}")

    # Practical examples
    print(f"\n{'='*60}")
    print("PRACTICAL USE CASES")
    print(f"{'='*60}\n")

    print("This assistant can be used for:")
    print("  1. Personal knowledge management")
    print("  2. Research note organization")
    print("  3. Code snippet library")
    print("  4. Meeting notes and action items")
    print("  5. Document summarization and retrieval")
    print("  6. Conversation history tracking")
    print("\nScaling path:")
    print("  - Current: Handles thousands of entries efficiently")
    print("  - Medium: Scale to millions with current architecture")
    print("  - Large: Migrate to Milvus + Spark for billions")

    print(f"\n{'='*60}")
    print("DEMO COMPLETE")
    print(f"{'='*60}")
    print("\nData persisted in:")
    print("  - Hot tier:  knowledge_hot/ (ChromaDB)")
    print("  - Cold tier: knowledge_cold/ (Parquet files)")
    print("\nTry running this demo multiple times to see persistence!")
