"""
Knowledge Retrieval Skill
Integrates with Stage B knowledge service

Creator: Hasibul Only
"""
import os
import sys

AI_CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if AI_CORE not in sys.path:
    sys.path.insert(0, AI_CORE)

def execute(input_data, context):
    """Retrieve knowledge from Stage B knowledge service"""
    query = input_data.get("query", "")
    account_id = input_data.get("account_id", context.get("account_id", ""))
    limit = input_data.get("limit", 5)
    
    try:
        from knowledge.knowledge_service import KnowledgeService
        knowledge_service = KnowledgeService()
        
        results = knowledge_service.search_knowledge(account_id, query, limit)
        
        return {
            "query": query,
            "results": results,
            "count": len(results),
            "status": "success"
        }
    except Exception as e:
        return {
            "query": query,
            "results": [],
            "count": 0,
            "error": str(e),
            "status": "failed"
        }
