"""
Mathematics and Data Agent
Handles calculations and data analysis

Creator: Hasibul Only
"""
def execute(input_data, context):
    """Execute mathematics agent"""
    task = input_data.get("task", "")
    data = input_data.get("data", None)
    
    if task == "calculate":
        expression = input_data.get("expression", "")
        try:
            result = eval(expression)  # Simple calculation for demo
            return {
                "agent": "mathematics",
                "task": "calculation",
                "result": {"expression": expression, "value": result},
                "status": "completed"
            }
        except:
            return {
                "agent": "mathematics",
                "task": "calculation",
                "error": "Invalid expression",
                "status": "failed"
            }
    
    return {
        "agent": "mathematics",
        "task": task,
        "result": "Task received",
        "status": "processed"
    }
