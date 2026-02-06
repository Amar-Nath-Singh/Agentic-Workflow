from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"


class LLMMessage(BaseModel):
    role: str  # "system", "user", "assistant", "tool"
    content: str
    name: Optional[str] = None
    
    class Config:
        use_enum_values = True


class ExecutionContext(BaseModel):
    """Context passed between nodes during execution"""
    input: Dict[str, Any] = {}
    
    # Final output from workflow
    output: Dict[str, Any] = {}
    
    # Main workflow: shared across main workflow agents
    shared_messages: List[LLMMessage] = []
    
    # All tools can access this (set via static config)
    shared_object: Dict[str, Any] = {}
    
    # Runtime variables
    variables: Dict[str, Any] = {}
    
    # Tool results
    tool_results: Dict[str, Any] = {}
    
    # Sub-agent outputs (completed tasks from sub-agents)
    subagent_outputs: Dict[str, Any] = {}
    
    # Current execution tracking
    current_node_id: Optional[str] = None
    execution_log: List[Dict] = []
    
    class Config:
        use_enum_values = True


class ExecutionStep(BaseModel):
    """Single step in execution"""
    node_id: str
    node_type: str
    node_label: str
    status: ExecutionStatus
    input_summary: Optional[Dict[str, Any]] = None
    output: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: datetime = datetime.now()
    duration_ms: Optional[int] = None
    
    class Config:
        use_enum_values = True


class ExecutionState(BaseModel):
    """Full execution state"""
    workflow_id: str
    execution_id: str
    status: ExecutionStatus
    context: ExecutionContext
    steps: List[ExecutionStep] = []
    current_step_index: int = -1
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    class Config:
        use_enum_values = True


class ExecutionLogMessage(BaseModel):
    """WebSocket log message"""
    type: str  # "started", "node_started", "node_output", "node_error", "completed", "failed"
    execution_id: str
    node_id: Optional[str] = None
    node_type: Optional[str] = None
    node_label: Optional[str] = None
    status: Optional[str] = None
    output: Optional[Dict] = None
    error: Optional[str] = None
    timestamp: datetime = datetime.now()
    
    class Config:
        use_enum_values = True
