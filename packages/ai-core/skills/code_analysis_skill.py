"""
Code Analysis Skill
Basic code structure analysis

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Analyze code structure"""
    code = input_data.get("code", "")
    language = input_data.get("language", "python")

    if not code:
        return {"error": "No code provided"}

    lines = code.split("\n")
    non_empty_lines = [l for l in lines if l.strip()]

    # Count structures
    functions = sum(1 for line in lines if "def " in line or "function " in line)
    classes = sum(1 for line in lines if "class " in line)
    imports = sum(1 for line in lines if "import " in line or "from " in line)
    comments = sum(1 for line in lines if line.strip().startswith("#") or line.strip().startswith("//"))

    return {
        "language": language,
        "total_lines": len(lines),
        "code_lines": len(non_empty_lines),
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "comments": comments,
        "comment_ratio": comments / len(lines) if lines else 0
    }
