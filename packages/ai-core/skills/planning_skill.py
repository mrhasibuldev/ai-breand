"""
Planning Skill
Basic task planning assistance

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Provide planning assistance"""
    goal = input_data.get("goal", "")
    context_input = input_data.get("context", "")

    if not goal:
        return {"error": "No goal provided"}

    # Generate basic plan structure
    steps = [
        {"step": 1, "action": "Define clear objectives"},
        {"step": 2, "action": "Identify required resources"},
        {"step": 3, "action": "Break down into subtasks"},
        {"step": 4, "action": "Set milestones and deadlines"},
        {"step": 5, "action": "Execute and monitor progress"}
    ]

    return {
        "goal": goal,
        "context": context_input,
        "plan": steps,
        "note": "Basic planning template (not AI-generated)"
    }
