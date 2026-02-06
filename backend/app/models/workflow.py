from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class NodeType(str, Enum):
    START = "start"
    AGENT = "agent"
    SUBAGENT = "subagent"
    TOOL = "tool"
    END = "end"


class Node(BaseModel):
    id: str
    type: NodeType
    position: Dict[str, float]
    data: Dict[str, Any]
    
    class Config:
        use_enum_values = True


class Edge(BaseModel):
    id: str
    source: str
    target: str
    animated: bool = False
    style: Optional[Dict] = None
    
    class Config:
        use_enum_values = True


class SharedObjectConfig(BaseModel):
    """Static configuration for shared object accessible to all tools"""
    dc_connection: Optional[Dict[str, Any]] = None
    api_keys: Optional[Dict[str, str]] = None
    base_url: Optional[str] = None
    custom_config: Dict[str, Any] = {}
    
    class Config:
        use_enum_values = True


class Workflow(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = None
    shared_object: Optional[SharedObjectConfig] = None
    nodes: List[Node]
    edges: List[Edge]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True
