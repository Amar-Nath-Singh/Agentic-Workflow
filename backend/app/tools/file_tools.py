import os
from pathlib import Path
from typing import Any, Dict, Optional


async def read_file(path: str, shared_object: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Read file contents from the filesystem"""
    try:
        abs_path = os.path.abspath(path)
        if not os.path.exists(abs_path):
            return {"error": f"File not found: {path}"}
        
        with open(abs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "path": path,
            "content": content,
            "size": len(content)
        }
    except Exception as e:
        return {"error": str(e), "path": path}


async def write_file(
    path: str,
    content: str,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Write content to a file"""
    try:
        abs_path = os.path.abspath(path)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return {
            "success": True,
            "path": path,
            "size": len(content)
        }
    except Exception as e:
        return {"error": str(e), "path": path}


async def list_files(
    path: str = ".",
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """List files in a directory"""
    try:
        abs_path = os.path.abspath(path)
        if not os.path.exists(abs_path):
            return {"error": f"Directory not found: {path}"}
        
        items = []
        for item in os.listdir(abs_path):
            item_path = os.path.join(abs_path, item)
            items.append({
                "name": item,
                "is_directory": os.path.isdir(item_path),
                "size": os.path.getsize(item_path) if os.path.isfile(item_path) else None
            })
        
        return {
            "path": path,
            "items": items,
            "count": len(items)
        }
    except Exception as e:
        return {"error": str(e), "path": path}
