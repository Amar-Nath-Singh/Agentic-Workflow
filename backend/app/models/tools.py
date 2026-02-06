from pydantic import BaseModel
from typing import Dict, Any, List, Optional


class ToolParameter(BaseModel):
    type: str
    description: str
    required: bool = False
    default: Optional[Any] = None
    
    class Config:
        use_enum_values = True


class ToolDefinition(BaseModel):
    """Definition of a tool that can be used by agents"""
    name: str
    description: str
    parameters: Dict[str, ToolParameter]
    category: str = "general"
    
    class Config:
        use_enum_values = True


class ToolResult(BaseModel):
    """Result from tool execution"""
    tool_name: str
    success: bool
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    
    class Config:
        use_enum_values = True


# Predefined tool definitions
PREDEFINED_TOOLS = {
    "web_search": ToolDefinition(
        name="web_search",
        description="Search the web for information",
        parameters={
            "query": ToolParameter(type="string", description="Search query", required=True)
        },
        category="web"
    ),
    "http_request": ToolDefinition(
        name="http_request",
        description="Make HTTP requests (GET, POST, PUT, DELETE)",
        parameters={
            "url": ToolParameter(type="string", description="Request URL", required=True),
            "method": ToolParameter(type="string", description="HTTP method", required=False, default="GET"),
            "headers": ToolParameter(type="object", description="Request headers", required=False, default={}),
            "body": ToolParameter(type="object", description="Request body (JSON)", required=False, default=None)
        },
        category="web"
    ),
    "read_file": ToolDefinition(
        name="read_file",
        description="Read file contents from the filesystem",
        parameters={
            "path": ToolParameter(type="string", description="File path to read", required=True)
        },
        category="file"
    ),
    "write_file": ToolDefinition(
        name="write_file",
        description="Write content to a file",
        parameters={
            "path": ToolParameter(type="string", description="File path to write", required=True),
            "content": ToolParameter(type="string", description="Content to write", required=True)
        },
        category="file"
    ),
    "list_files": ToolDefinition(
        name="list_files",
        description="List files in a directory",
        parameters={
            "path": ToolParameter(type="string", description="Directory path", required=False, default=".")
        },
        category="file"
    ),
    "calculator": ToolDefinition(
        name="calculator",
        description="Evaluate mathematical expressions",
        parameters={
            "expression": ToolParameter(type="string", description="Math expression (e.g., '2+3*5')", required=True)
        },
        category="data"
    ),
    "json_parse": ToolDefinition(
        name="json_parse",
        description="Parse a JSON string into an object",
        parameters={
            "json_string": ToolParameter(type="string", description="JSON string to parse", required=True)
        },
        category="data"
    ),
    "json_format": ToolDefinition(
        name="json_format",
        description="Format a JSON object as a string",
        parameters={
            "data": ToolParameter(type="object", description="Data to format as JSON", required=True)
        },
        category="data"
    ),
    "concat": ToolDefinition(
        name="concat",
        description="Concatenate multiple strings",
        parameters={
            "strings": ToolParameter(type="array", description="List of strings to concatenate", required=True),
            "separator": ToolParameter(type="string", description="Separator between strings", required=False, default="")
        },
        category="data"
    ),
    "slice": ToolDefinition(
        name="slice",
        description="Extract a substring or slice from a string",
        parameters={
            "text": ToolParameter(type="string", description="Input string", required=True),
            "start": ToolParameter(type="integer", description="Start index", required=False, default=0),
            "end": ToolParameter(type="integer", description="End index (exclusive)", required=False, default=None)
        },
        category="data"
    )
}
