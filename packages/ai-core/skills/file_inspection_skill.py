"""
File Inspection Skill
Basic file information retrieval

Creator: Hasibul Only
"""
import os

def execute(input_data, context):
    """Inspect file information"""
    file_path = input_data.get("file_path", "")

    if not file_path:
        return {"error": "No file path provided"}

    try:
        if not os.path.exists(file_path):
            return {"error": "File not found"}

        stat = os.stat(file_path)
        return {
            "file_path": file_path,
            "exists": True,
            "size_bytes": stat.st_size,
            "modified": stat.st_mtime,
            "is_file": os.path.isfile(file_path),
            "is_directory": os.path.isdir(file_path)
        }
    except Exception as e:
        return {"error": f"Inspection failed: {str(e)}"}
