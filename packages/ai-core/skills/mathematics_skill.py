"""
Mathematics Skill
Basic mathematical calculations

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Perform mathematical calculations"""
    expression = input_data.get("expression", "")

    if not expression:
        return {"error": "No expression provided"}

    try:
        # Safe evaluation of basic math
        allowed_names = {"abs": abs, "round": round, "min": min, "max": max}
        allowed_ops = {"+", "-", "*", "/", "**", "%"}

        # Very basic parsing (simplified for safety)
        if "+" in expression:
            parts = expression.split("+")
            result = sum(float(p.strip()) for p in parts)
        elif "-" in expression:
            parts = expression.split("-")
            result = float(parts[0].strip())
            for p in parts[1:]:
                result -= float(p.strip())
        elif "*" in expression:
            parts = expression.split("*")
            result = 1
            for p in parts:
                result *= float(p.strip())
        elif "/" in expression:
            parts = expression.split("/")
            result = float(parts[0].strip())
            for p in parts[1:]:
                result /= float(p.strip())
        else:
            result = float(expression)

        return {
            "expression": expression,
            "result": result,
            "type": "arithmetic"
        }
    except Exception as e:
        return {"error": f"Calculation failed: {str(e)}"}
