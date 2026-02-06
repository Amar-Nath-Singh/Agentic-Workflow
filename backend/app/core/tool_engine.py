import re
import json
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from app.models.execution import LLMMessage


TOOL_CALL_PATTERN = r'\{\{\s*TOOL\s*:\s*(\w+)\s*:\s*([^}]+)\s*\}\}'
TOOL_CALL_PATTERN_ALT = r'\[TOOL_CALL\]\s*(\w+)\s*\|\s*([^]]+)\s*\[\/TOOL_CALL\]'


@dataclass
class ToolCall:
    tool: str
    params: Dict[str, Any]
    raw: str


ToolRegistry = Dict[str, Callable[..., Any]]


class ToolEngine:
    """Parses and executes tool calls from agent responses"""
    
    def __init__(self, tool_registry: ToolRegistry):
        self.tool_registry = tool_registry
    
    def parse_tool_calls(self, response: str) -> List[ToolCall]:
        """Extract tool calls from agent response"""
        calls = []
        
        for match in re.finditer(TOOL_CALL_PATTERN, response):
            tool_name = match.group(1)
            param_str = match.group(2)
            params = self._parse_params(param_str)
            calls.append(ToolCall(
                tool=tool_name,
                params=params,
                raw=match.group(0)
            ))
        
        if not calls:
            for match in re.finditer(TOOL_CALL_PATTERN_ALT, response):
                tool_name = match.group(1)
                param_str = match.group(2)
                params = self._parse_params(param_str)
                calls.append(ToolCall(
                    tool=tool_name,
                    params=params,
                    raw=match.group(0)
                ))
        
        return calls
    
    def _parse_params(self, param_str: str) -> Dict[str, Any]:
        """Parse parameter string into dict"""
        params = {}
        for pair in param_str.split(','):
            if '=' in pair:
                key, value = pair.split('=', 1)
                key = key.strip()
                value = value.strip()
                
                if value.isdigit():
                    value = int(value)
                elif value.replace('.', '').isdigit():
                    value = float(value)
                elif value.lower() in ('true', 'false'):
                    value = value.lower() == 'true'
                elif value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                
                params[key] = value
        return params
    
    async def execute_tool_call(
        self,
        tool_call: ToolCall,
        shared_object: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a single tool call"""
        
        tool_name = tool_call.tool
        params = tool_call.params
        
        if tool_name not in self.tool_registry:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}",
                "tool": tool_name
            }
        
        try:
            result = await self.tool_registry[tool_name](**params, shared_object=shared_object)
            return {
                "success": True,
                "result": result,
                "tool": tool_name
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tool": tool_name
            }
    
    async def execute_tool_calls(
        self,
        response: str,
        shared_object: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute all tool calls in response and return cleaned response"""
        
        calls = self.parse_tool_calls(response)
        
        if not calls:
            return {
                "response": response,
                "tool_results": {},
                "has_tools": False
            }
        
        tool_results = {}
        
        for call in calls:
            result = await self.execute_tool_call(call, shared_object)
            tool_results[call.tool] = result
        
        cleaned_response = self.clean_response(response)
        
        return {
            "response": cleaned_response,
            "tool_results": tool_results,
            "has_tools": True
        }
    
    def clean_response(self, response: str) -> str:
        """Remove tool call markers from response"""
        cleaned = re.sub(TOOL_CALL_PATTERN, '', response)
        cleaned = re.sub(TOOL_CALL_PATTERN_ALT, '', cleaned)
        return cleaned.strip()
    
    def is_valid_tool_call(self, tool_name: str) -> bool:
        """Check if tool exists in registry"""
        return tool_name in self.tool_registry
