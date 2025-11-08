"""
Chatbot Long-Term Memory Demo

This demonstrates a practical use case: a chatbot that remembers
past conversations using the hybrid memory system.

Features:
- Stores conversation history
- Retrieves relevant past context
- Automatically archives old conversations
- Scales from personal use to enterprise
"""

from hybrid_memory import HybridMemorySystem
from datetime import datetime, timedelta
import random


class ChatbotWithMemory:
    """A chatbot with long-term memory capabilities."""

    def __init__(self, bot_name: str = "MemoryBot"):
        """
        Initialize chatbot with memory system.

        Args:
            bot_name: Name of the chatbot
        """
        self.bot_name = bot_name
        self.memory = HybridMemorySystem(
            hot_db_path="chatbot_memory_hot",
            cold_storage_path="chatbot_memory_cold",
            hot_tier_days=30,  # Keep last 30 days in hot tier
            collection_name="conversations"
        )

        self.conversation_count = 0

    def remember(self, user_id: str, user_message: str, bot_response: str,
                 timestamp: datetime = None):
        """
        Store a conversation turn in memory.

        Args:
            user_id: User identifier
            user_message: What the user said
            bot_response: How the bot responded
            timestamp: When this happened (defaults to now)
        """
        if timestamp is None:
            timestamp = datetime.now()

        self.conversation_count += 1
        memory_id = f"conv_{user_id}_{timestamp.strftime('%Y%m%d_%H%M%S')}_{self.conversation_count}"

        # Store the full exchange
        exchange_text = f"User: {user_message}\n{self.bot_name}: {bot_response}"

        metadata = {
            "user_id": user_id,
            "user_message": user_message,
            "bot_response": bot_response,
            "type": "conversation"
        }

        self.memory.add_memory(memory_id, exchange_text, metadata, timestamp)

    def recall(self, user_id: str, query: str, n_results: int = 3) -> list:
        """
        Recall relevant past conversations.

        Args:
            user_id: User identifier
            query: What to search for
            n_results: How many results to return

        Returns:
            List of relevant past conversations
        """
        # Query with user filter
        results = self.memory.query_memory(
            query=query,
            n_results=n_results * 2,  # Get more, then filter by user
            include_cold=True,
            where={"user_id": user_id}
        )

        # Filter and format results
        relevant = []
        for result in results['combined'][:n_results]:
            relevant.append({
                'timestamp': result['metadata'].get('timestamp'),
                'user_message': result['metadata'].get('user_message'),
                'bot_response': result['metadata'].get('bot_response'),
                'tier': result['tier'],
                'relevance': 1 - result['distance']  # Convert distance to similarity
            })

        return relevant

    def respond_with_context(self, user_id: str, user_message: str) -> str:
        """
        Generate a response using relevant past context.

        Args:
            user_id: User identifier
            user_message: User's current message

        Returns:
            Bot's response
        """
        # Recall relevant past conversations
        context = self.recall(user_id, user_message, n_results=2)

        # Generate response (in production, use an LLM with the context)
        if context and context[0]['relevance'] > 0.5:
            # We found relevant context
            past_msg = context[0]['user_message']
            bot_response = (
                f"I remember we discussed something similar before! "
                f"You mentioned: '{past_msg[:50]}...'. "
                f"Let me help you with that again."
            )
        else:
            # No relevant context
            bot_response = "I'm here to help! Tell me more."

        # Store this exchange
        self.remember(user_id, user_message, bot_response)

        return bot_response

    def show_user_history(self, user_id: str):
        """Show conversation history for a user."""
        print(f"\n[HISTORY] Conversation history for {user_id}:")
        print("="*60)

        # Get all conversations for this user
        results = self.memory.query_memory(
            query="conversation",  # Get any conversation
            n_results=50,
            include_cold=True,
            where={"user_id": user_id}
        )

        for i, result in enumerate(results['combined'][:10], 1):
            timestamp = result['metadata'].get('timestamp', 'Unknown')
            user_msg = result['metadata'].get('user_message', '')
            bot_msg = result['metadata'].get('bot_response', '')
            tier = result['tier']

            print(f"\n{i}. [{tier.upper()}] {timestamp}")
            print(f"   User: {user_msg}")
            print(f"   Bot:  {bot_msg}")

    def archive_old_conversations(self):
        """Archive old conversations to cold tier."""
        self.memory.archive_old_memories(dry_run=False)

    def get_stats(self):
        """Get memory statistics."""
        return self.memory.get_stats()


# Demo
if __name__ == "__main__":
    print("="*60)
    print("CHATBOT WITH LONG-TERM MEMORY - DEMO")
    print("="*60)

    # Initialize chatbot
    bot = ChatbotWithMemory(bot_name="MemoryBot")

    # Simulate conversations over time
    print("\n[BOT] Simulating conversations...")

    # Recent conversations (stay in hot tier)
    conversations_recent = [
        ("alice", "How do I learn Python?", "Python is great! Start with the basics..."),
        ("alice", "What's a vector database?", "A vector database stores embeddings..."),
        ("bob", "Tell me about machine learning", "Machine learning is fascinating..."),
        ("alice", "Can you explain embeddings?", "Embeddings are vector representations..."),
    ]

    for user_id, user_msg, bot_msg in conversations_recent:
        bot.remember(user_id, user_msg, bot_msg, timestamp=datetime.now() - timedelta(days=random.randint(1, 5)))
        print(f"[OK] Stored conversation with {user_id}")

    # Old conversations (will be archived)
    conversations_old = [
        ("alice", "I'm interested in programming", "That's great! I can help..."),
        ("bob", "What are neural networks?", "Neural networks are..."),
        ("alice", "How does Python handle lists?", "Python lists are versatile..."),
    ]

    for user_id, user_msg, bot_msg in conversations_old:
        bot.remember(user_id, user_msg, bot_msg, timestamp=datetime.now() - timedelta(days=random.randint(35, 45)))
        print(f"[OK] Stored old conversation with {user_id}")

    # Show initial stats
    print("\n" + "="*60)
    print("INITIAL STATE")
    bot.memory.print_stats()

    # Demonstrate context-aware response
    print("\n" + "="*60)
    print("CONTEXT-AWARE CONVERSATION")
    print("="*60)

    print("\nAlice asks a new question about Python...")
    response = bot.respond_with_context("alice", "I want to learn more about Python programming")
    print(f"\n{bot.bot_name}: {response}")

    # Show conversation history for Alice
    bot.show_user_history("alice")

    # Archive old memories
    print("\n" + "="*60)
    print("ARCHIVING OLD CONVERSATIONS")
    print("="*60)
    bot.archive_old_conversations()

    # Show stats after archiving
    bot.memory.print_stats()

    # Demonstrate hybrid search (should find archived conversation)
    print("\n" + "="*60)
    print("HYBRID SEARCH (HOT + COLD TIERS)")
    print("="*60)

    print("\nSearching for 'neural networks' (should find in cold tier)...")
    context = bot.recall("bob", "tell me about neural networks", n_results=3)

    if context:
        print(f"\n[OK] Found {len(context)} relevant conversations:")
        for i, conv in enumerate(context, 1):
            print(f"\n{i}. [{conv['tier'].upper()}] Relevance: {conv['relevance']:.2f}")
            print(f"   User: {conv['user_message']}")
            print(f"   Bot: {conv['bot_response'][:60]}...")
    else:
        print("No relevant context found")

    # Final stats
    print("\n" + "="*60)
    print("FINAL STATE")
    bot.memory.print_stats()

    print("\n" + "="*60)
    print("SCALING CONSIDERATIONS")
    print("="*60)
    print("""
This demo shows a simple chatbot memory system that can scale:

SMALL SCALE (thousands of conversations):
- Current setup works perfectly
- ChromaDB handles everything
- Single machine deployment

MEDIUM SCALE (millions of conversations):
- Current hybrid approach works well
- Add caching layer (Redis)
- Optimize archiving frequency
- Consider read replicas

LARGE SCALE (billions of conversations):
- Replace ChromaDB with Milvus/Weaviate
- Use Spark for batch processing cold tier
- Implement sharding by user_id
- Add distributed caching
- Use managed vector DB service

The architecture stays the same - you just swap components!
    """)
