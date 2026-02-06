import json
import re
from typing import Any, Dict, List, Optional


async def calculator(
    expression: str,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Evaluate mathematical expressions safely"""
    try:
        if not re.match(r'^[\d\+\-\*/\(\)\.\s]+$', expression):
            return {"error": "Invalid expression - only numbers and operators allowed"}
        
        result = eval(expression)
        return {
            "expression": expression,
            "result": result,
            "type": type(result).__name__
        }
    except Exception as e:
        return {"error": str(e), "expression": expression}


async def json_parse(
    json_string: str,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Parse a JSON string into an object"""
    try:
        data = json.loads(json_string)
        return {
            "success": True,
            "data": data,
            "type": type(data).__name__
        }
    except json.JSONDecodeError as e:
        return {"error": str(e), "position": e.pos}


async def json_format(
    data: Any,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Format a data object as a JSON string"""
    try:
        json_string = json.dumps(data, indent=2)
        return {
            "success": True,
            "json": json_string,
            "length": len(json_string)
        }
    except Exception as e:
        return {"error": str(e)}


async def concat(
    strings: List[str],
    separator: str = "",
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Concatenate multiple strings"""
    try:
        result = separator.join(str(s) for s in strings)
        return {
            "result": result,
            "length": len(result),
            "count": len(strings)
        }
    except Exception as e:
        return {"error": str(e)}


async def slice_text(
    text: str,
    start: int = 0,
    end: Optional[int] = None,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Extract a substring from a string"""
    try:
        if end is None:
            end = len(text)
        result = text[start:end]
        return {
            "original": text,
            "result": result,
            "start": start,
            "end": end,
            "length": len(result)
        }
    except Exception as e:
        return {"error": str(e)}


# Alias for backwards compatibility
slice_fn = slice_text
