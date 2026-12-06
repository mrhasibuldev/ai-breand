"""
NexusAI Tool Registry - Tool Management

Responsibilities:
- Register deterministic tools
- Tool execution
- Tool permission management
- Tool execution validation

Creator: Hasibul only
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum
import uuid


class ToolType(Enum):
    """Type of tool"""
    CALCULATOR = "calculator"
    CODE_EXECUTION = "code_execution"
    WEB_BROWSER = "web_browser"
    FILE_OPERATION = "file_operation"
    DATABASE_QUERY = "database_query"
    API_CALL = "api_call"


@dataclass
class Tool:
    """Tool definition"""
    tool_id: str
    name: str
    description: str
    tool_type: ToolType
    function: Callable
    requires_permission: bool = False
    parameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    """Result of tool execution"""
    success: bool
    tool_id: str
    result: Any
    execution_time_ms: float
    error: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ToolRegistry:
    """
    NexusAI Tool Registry
    
    Manages deterministic tools that can be used alongside neural models.
    """

    def __init__(self):
        self.tools: Dict[str, Tool] = {}
        self.tool_permissions: Dict[str, Dict[str, bool]] = {}  # user_id -> {tool_id: allowed}

    def register_tool(self, tool: Tool) -> bool:
        """
        Register a tool.
        
        Returns:
            True if registered, False if tool_id already exists
        """
        if tool.tool_id in self.tools:
            return False
        
        self.tools[tool.tool_id] = tool
        return True

    def unregister_tool(self, tool_id: str) -> bool:
        """
        Unregister a tool.
        
        Returns:
            True if unregistered, False if tool_id not found
        """
        if tool_id not in self.tools:
            return False
        
        del self.tools[tool_id]
        return True

    def get_tool(self, tool_id: str) -> Optional[Tool]:
        """
        Get a tool by ID.
        
        Returns:
            Tool or None if not found
        """
        return self.tools.get(tool_id)

    def list_tools(self, tool_type: Optional[ToolType] = None) -> List[Tool]:
        """
        List all tools or tools of a specific type.
        
        Returns:
            List of Tool
        """
        if tool_type:
            return [t for t in self.tools.values() if t.tool_type == tool_type]
        
        return list(self.tools.values())

    def grant_permission(self, user_id: str, tool_id: str) -> bool:
        """
        Grant permission for a user to use a tool.
        
        Returns:
            True if granted, False if tool not found
        """
        if tool_id not in self.tools:
            return False
        
        if user_id not in self.tool_permissions:
            self.tool_permissions[user_id] = {}
        
        self.tool_permissions[user_id][tool_id] = True
        return True

    def revoke_permission(self, user_id: str, tool_id: str) -> bool:
        """
        Revoke permission for a user to use a tool.
        
        Returns:
            True if revoked, False if permission not found
        """
        if user_id not in self.tool_permissions:
            return False
        
        if tool_id not in self.tool_permissions[user_id]:
            return False
        
        del self.tool_permissions[user_id][tool_id]
        return True

    def has_permission(self, user_id: str, tool_id: str) -> bool:
        """
        Check if a user has permission to use a tool.
        
        Returns:
            True if permission granted, False otherwise
        """
        if user_id not in self.tool_permissions:
            return False
        
        return self.tool_permissions[user_id].get(tool_id, False)

    def execute_tool(self, tool_id: str, parameters: Dict[str, Any], user_id: Optional[str] = None) -> ToolResult:
        """
        Execute a tool.
        
        Returns:
            ToolResult
        """
        import time

        tool = self.get_tool(tool_id)
        if not tool:
            return ToolResult(
                success=False,
                tool_id=tool_id,
                result=None,
                execution_time_ms=0.0,
                error={"code": "TOOL_NOT_FOUND", "message": f"Tool {tool_id} not found"}
            )

        # Check permission if required
        if tool.requires_permission and user_id:
            if not self.has_permission(user_id, tool_id):
                return ToolResult(
                    success=False,
                    tool_id=tool_id,
                    result=None,
                    execution_time_ms=0.0,
                    error={"code": "PERMISSION_DENIED", "message": f"User {user_id} does not have permission to use tool {tool_id}"}
                )

        # Execute tool
        start_time = time.time()
        try:
            result = tool.function(**parameters)
            execution_time_ms = (time.time() - start_time) * 1000
            
            return ToolResult(
                success=True,
                tool_id=tool_id,
                result=result,
                execution_time_ms=execution_time_ms
            )
        except Exception as e:
            execution_time_ms = (time.time() - start_time) * 1000
            
            return ToolResult(
                success=False,
                tool_id=tool_id,
                result=None,
                execution_time_ms=execution_time_ms,
                error={"code": "EXECUTION_ERROR", "message": str(e)}
            )


# Built-in tools

def calculate(expression: str) -> float:
    """
    Safe mathematical calculator.
    
    Args:
        expression: Mathematical expression to evaluate
    
    Returns:
        Result of calculation
    """
    # Use eval with restricted globals for safety
    allowed_names = {
        "__builtins__": {},
        "abs": abs,
        "round": round,
        "min": min,
        "max": max,
        "sum": sum,
        "pow": pow,
    }
    
    # Add math functions
    import math
    allowed_names.update({
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "sqrt": math.sqrt,
        "log": math.log,
        "log10": math.log10,
        "pi": math.pi,
        "e": math.e,
    })
    
    try:
        result = eval(expression, allowed_names, {})
        return float(result)
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")


# Initialize built-in tools
def initialize_built_in_tools(registry: ToolRegistry):
    """Initialize built-in tools"""
    calculator_tool = Tool(
        tool_id="calculator",
        name="Mathematical Calculator",
        description="Deterministic mathematical calculator for arithmetic and scientific calculations",
        tool_type=ToolType.CALCULATOR,
        function=calculate,
        requires_permission=False,
        parameters={
            "expression": {
                "type": "string",
                "description": "Mathematical expression to evaluate",
                "required": True
            }
        }
    )
    
    registry.register_tool(calculator_tool)
