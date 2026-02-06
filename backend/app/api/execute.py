from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
from app.services.storage import WorkflowStorage

router = APIRouter()
storage = WorkflowStorage()


class ExecuteRequest(BaseModel):
    workflow_id: str
    input_data: Dict[str, Any] = {}


class ExecuteResponse(BaseModel):
    execution_id: str
    status: str
    result: Optional[Dict] = None
    error: Optional[str] = None


# Global executor reference (set in main.py)
_executor = None

@router.post("/")
async def execute_workflow(request: ExecuteRequest) -> Dict[str, Any]:
    """Execute a workflow"""
    global _executor
    
    if _executor is None:
        raise HTTPException(
            status_code=500, 
            detail="Executor not initialized"
        )
    
    try:
        result = await _executor.execute_workflow(
            request.workflow_id,
            request.input_data
        )
        
        return {
            "execution_id": result.execution_id,
            "status": result.status.value,
            "result": {
                "output": result.context.output if result.context else {},
                "steps_count": len(result.steps),
                "tool_calls": list(result.context.tool_results.keys()) if result.context else []
            },
            "error": None
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def set_executor(executor):
    """Set the global executor instance"""
    global _executor
    _executor = executor
