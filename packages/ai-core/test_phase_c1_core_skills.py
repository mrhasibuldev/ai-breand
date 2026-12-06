"""
Test Phase C1 Core Skills
Register and test the 5 core skills

Creator: Hasibul Only
"""
import os
import sys

# Set up paths - file is in packages/ai-core, so go up twice to get to repo root
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "skills"))

# Import after path setup
try:
    from skill_contracts import SkillDefinition
    from skill_registry import SkillRegistry
except ImportError as e:
    print(f"Import error: {e}")
    print(f"REPO_ROOT: {REPO_ROOT}")
    print(f"sys.path: {sys.path}")
    raise

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C1 Core Skills Test")
    print("=" * 60)

    try:
        registry = SkillRegistry()
        print(f"Registry initialized with {len(registry._skills)} existing skills")

        # Register 5 core skills - use direct module names
        skills_to_register = [
            SkillDefinition(
                skill_id="conversation",
                name="Conversation Skill",
                description="Handle conversation flow",
                category="conversation",
                execution_handler="conversation_skill"  # No .execute suffix
            ),
            SkillDefinition(
                skill_id="language_detection",
                name="Language Detection",
                description="Detect language of text",
                category="language",
                execution_handler="language_detection_skill"
            ),
            SkillDefinition(
                skill_id="summarization",
                name="Summarization",
                description="Summarize text",
                category="language",
                execution_handler="summarization_skill"
            ),
            SkillDefinition(
                skill_id="translation",
                name="Translation",
                description="Translate text (stub)",
                category="language",
                execution_handler="translation_skill"
            ),
            SkillDefinition(
                skill_id="knowledge_retrieval",
                name="Knowledge Retrieval",
                description="Retrieve knowledge from database",
                category="knowledge",
                execution_handler="knowledge_retrieval_skill"
            )
        ]

        # Get a test account ID
        with registry.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            row = cur.fetchone()
            if row:
                account_id = str(row[0])
            else:
                raise Exception("No accounts found")

        print(f"Using account_id: {account_id}")

        # Register skills
        for skill_def in skills_to_register:
            try:
                registry.register_skill(skill_def)
                print(f"Registered: {skill_def.skill_id}")
            except Exception as e:
                print(f"Failed to register {skill_def.skill_id}: {e}")

        # Test skill execution
        print("\n--- Testing Skills ---")

        # Test language detection
        result = registry.execute_skill("language_detection", account_id, {"text": "Hello world"}, {})
        print(f"Language detection: {result.status}")
        if result.error:
            print(f"  Error: {result.error}")
        if result.output:
            print(f"  Output: {result.output}")

        # Test summarization
        result = registry.execute_skill("summarization", account_id, {"text": "This is a test. This is only a test. In case of emergency, this would be real."}, {})
        print(f"Summarization: {result.status}")
        if result.error:
            print(f"  Error: {result.error}")
        if result.output:
            print(f"  Output: {result.output}")

        # Test conversation
        result = registry.execute_skill("conversation", account_id, {"message": "Hello"}, {})
        print(f"Conversation: {result.status}")
        if result.error:
            print(f"  Error: {result.error}")
        if result.output:
            print(f"  Output: {result.output}")

        # Test translation (stub)
        result = registry.execute_skill("translation", account_id, {"text": "Hello", "target_language": "spanish"}, {})
        print(f"Translation: {result.status}")
        if result.error:
            print(f"  Error: {result.error}")
        if result.output:
            print(f"  Output: {result.output}")

        # Test knowledge retrieval
        result = registry.execute_skill("knowledge_retrieval", account_id, {"query": "NexusAI"}, {"account_id": account_id})
        print(f"Knowledge retrieval: {result.status}")
        if result.error:
            print(f"  Error: {result.error}")
        if result.output:
            print(f"  Output: {result.output}")

        # Test health monitoring
        print("\n--- Skill Health ---")
        health = registry.get_skill_health("language_detection")
        print(f"Language detection health: {health.status}, success_rate: {health.success_rate}")

        print("\n" + "=" * 60)
        print("Phase C1 Core Skills Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if registry and registry.db_connection and not registry.db_connection.closed:
            registry.db_connection.close()
            print("Database connection closed")
