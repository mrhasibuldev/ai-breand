"""
File Search Skill
Basic file search using os.walk (deterministic, not neural)

Creator: Hasibul Only
"""
import os

def execute(input_data, context):
    """Search for files by pattern"""
    search_path = input_data.get("path", ".")
    pattern = input_data.get("pattern", "")
    
    if not pattern:
        return {"error": "No search pattern provided"}
    
    try:
        results = []
        for root, dirs, files in os.walk(search_path):
            for file in files:
                if pattern.lower() in file.lower():
                    full_path = os.path.join(root, file)
                    results.append({
                        "path": full_path,
                        "name": file,
                        "size": os.path.getsize(full_path)
                    })
        
        return {
            "results": results[:50],  # Limit to 50 results
            "count": len(results),
            "pattern": pattern,
            "search_path": search_path,
            "method": "filesystem_walk"
        }
    except Exception as e:
        return {"error": f"Search failed: {str(e)}"}
