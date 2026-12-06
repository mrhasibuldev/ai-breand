"""
Update stub skills to use new implementations

Creator: Hasibul Only
"""
import os
import sys

AI_CORE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(AI_CORE))
sys.path.insert(0, AI_CORE)
sys.path.insert(0, os.path.join(AI_CORE, "skills"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "contracts"))

from skills.skill_registry import SkillRegistry
from skill_contracts import SkillDefinition

if __name__ == "__main__":
    print("=" * 60)
    print("Updating Stub Skills")
    print("=" * 60)

    registry = SkillRegistry()

    # Update stub skills with new handlers
    stub_updates = [
        ("translation", "skills.translation_skill"),
        ("code_generation", "skills.code_generation_skill"),
        ("document_generation", "skills.document_generation_skill"),
        ("file_search", "skills.file_search_skill")
    ]

    print("\n--- Updating Skill Handlers ---")
    for skill_id, handler in stub_updates:
        try:
            # Get existing skill data
            skill_data = registry._skills.get(skill_id)
            if skill_data:
                skill_def = SkillDefinition(
                    skill_id=skill_id,
                    name=skill_data.get("name", skill_id),
                    description=skill_data.get("description", ""),
                    category=skill_data.get("category", ""),
                    execution_handler=handler,
                    version="1.1.0"
                )
                # Update in database
                with registry.db_connection.cursor() as cur:
                    cur.execute("""
                        UPDATE nexus.skill_registry
                        SET execution_handler = %s, version = %s, updated_at = clock_timestamp()
                        WHERE skill_id = %s
                    """, (handler, "1.1.0", skill_id))
                    registry.db_connection.commit()
                print(f"[OK] {skill_id} -> {handler}")
            else:
                print(f"[SKIP] {skill_id} not found")
        except Exception as e:
            print(f"[ERROR] {skill_id}: {e}")

    print("\n--- Verification ---")
    # Reload from database
    registry._load_from_database()
    for skill_id, handler in stub_updates:
        skill = registry._skills.get(skill_id, {})
        print(f"  {skill_id}: {skill.get('execution_handler', 'N/A')}")

    print("\n" + "=" * 60)
    print("Stub Skills Update Complete")
    print("=" * 60)
