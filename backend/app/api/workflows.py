from fastapi import APIRouter, HTTPException
from typing import Dict, Any, Optional
from app.models.workflow import Workflow
from app.services.storage import WorkflowStorage

router = APIRouter()
storage = WorkflowStorage()


@router.get("/")
async def list_workflows() -> Dict[str, Any]:
    """List all workflows"""
    workflows = storage.list_workflows()
    return {"workflows": workflows, "count": len(workflows)}


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: str) -> Dict[str, Any]:
    """Get a specific workflow"""
    workflow = storage.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.post("/")
async def create_workflow(workflow: Workflow) -> Dict[str, Any]:
    """Create a new workflow"""
    result = storage.create_workflow(workflow)
    return result


@router.put("/{workflow_id}")
async def update_workflow(workflow_id: str, workflow: Workflow) -> Dict[str, Any]:
    """Update a workflow"""
    result = storage.update_workflow(workflow_id, workflow)
    return result


@router.delete("/{workflow_id}")
async def delete_workflow(workflow_id: str) -> Dict[str, Any]:
    """Delete a workflow"""
    deleted = storage.delete_workflow(workflow_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"message": "Workflow deleted successfully"}


@router.post("/{workflow_id}/duplicate")
async def duplicate_workflow(
    workflow_id: str,
    new_name: Optional[str] = None
) -> Dict[str, Any]:
    """Duplicate a workflow"""
    try:
        result = storage.duplicate_workflow(workflow_id, new_name)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
