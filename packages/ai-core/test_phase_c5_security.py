"""
Test Phase C5 Security and Permissions
Test tool registry and approval system

Creator: Hasibul Only
"""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core"))
sys.path.insert(0, os.path.join(REPO_ROOT, "packages", "ai-core", "security"))

from security.tool_permission_registry import ToolPermissionRegistry, PermissionLevel

if __name__ == "__main__":
    print("=" * 60)
    print("Phase C5 Security and Permissions Test")
    print("=" * 60)

    try:
        registry = ToolPermissionRegistry()

        # Register tools (check if already registered)
        print("\n--- Registering Tools ---")
        try:
            registry.register_tool("file_read", "File Read", "Read file contents", PermissionLevel.LEVEL_0, ["programming", "research"])
        except:
            print("Tools already registered from previous run")
        try:
            registry.register_tool("file_write", "File Write", "Write to files", PermissionLevel.LEVEL_2, ["programming"])
        except:
            pass
        try:
            registry.register_tool("github_push", "GitHub Push", "Push to GitHub", PermissionLevel.LEVEL_3, ["system_operations"])
        except:
            pass

        # Get account ID
        with registry.db_connection.cursor() as cur:
            cur.execute("SELECT id FROM nexus.accounts LIMIT 1")
            account_id = str(cur.fetchone()[0])

        print(f"Using account_id: {account_id}")

        # Test permission check
        print("\n--- Testing Permission Check ---")
        allowed = registry.check_permission(account_id, "file_read", "programming")
        print(f"File read by programming agent: {allowed}")

        # Test approval workflow
        print("\n--- Testing Approval Workflow ---")
        approval_id = registry.create_approval_request(account_id, "github_push", "push_code", {"repo": "test"})
        print(f"Created approval: {approval_id}")

        # Check approval (should be false - not approved yet)
        approved = registry.check_approval(approval_id)
        print(f"Approval valid before approval: {approved}")

        # Approve
        registry.approve_request(approval_id, account_id)
        approved = registry.check_approval(approval_id)
        print(f"Approval valid after approval: {approved}")

        print("\n" + "=" * 60)
        print("Phase C5 Security and Permissions Test Complete")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if registry and registry.db_connection and not registry.db_connection.closed:
            registry.db_connection.close()
            print("Database connection closed")
