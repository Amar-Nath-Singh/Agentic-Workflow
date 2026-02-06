import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from app.config import WORKFLOWS_DIR
from app.models.workflow import Workflow


class WorkflowStorage:
    """Storage for workflows as JSON files"""
    
    def __init__(self, base_dir: str = WORKFLOWS_DIR):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
    
    def _workflow_path(self, workflow_id: str) -> Path:
        """Get file path for a workflow"""
        return self.base_dir / f"{workflow_id}.json"
    
    def list_workflows(self) -> List[Dict[str, Any]]:
        """List all workflows"""
        workflows = []
        for filepath in self.base_dir.glob("*.json"):
            try:
                with open(filepath, 'r') as f:
                    workflow = json.load(f)
                    workflows.append({
                        "id": workflow.get("id"),
                        "name": workflow.get("name"),
                        "description": workflow.get("description"),
                        "created_at": workflow.get("created_at"),
                        "updated_at": workflow.get("updated_at"),
                        "node_count": len(workflow.get("nodes", []))
                    })
            except Exception:
                continue
        return workflows
    
    def get_workflow(self, workflow_id: str) -> Optional[Dict]:
        """Get a workflow by ID"""
        filepath = self._workflow_path(workflow_id)
        if not filepath.exists():
            return None
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def create_workflow(self, workflow: Workflow) -> Dict[str, Any]:
        """Create a new workflow"""
        workflow_data = workflow.model_dump()
        workflow_id = workflow_data.get("id") or self._generate_id()
        workflow_data["id"] = workflow_id
        workflow_data["created_at"] = datetime.now().isoformat()
        workflow_data["updated_at"] = datetime.now().isoformat()
        
        filepath = self._workflow_path(workflow_id)
        with open(filepath, 'w') as f:
            json.dump(workflow_data, f, indent=2)
        
        return workflow_data
    
    def update_workflow(self, workflow_id: str, workflow: Workflow) -> Dict[str, Any]:
        """Update an existing workflow"""
        workflow_data = workflow.model_dump()
        workflow_data["id"] = workflow_id
        workflow_data["updated_at"] = datetime.now().isoformat()
        
        if "created_at" not in workflow_data:
            workflow_data["created_at"] = datetime.now().isoformat()
        
        filepath = self._workflow_path(workflow_id)
        with open(filepath, 'w') as f:
            json.dump(workflow_data, f, indent=2)
        
        return workflow_data
    
    def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow"""
        filepath = self._workflow_path(workflow_id)
        if filepath.exists():
            filepath.unlink()
            return True
        return False
    
    def duplicate_workflow(
        self, 
        workflow_id: str, 
        new_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Duplicate a workflow with a new ID"""
        original = self.get_workflow(workflow_id)
        if not original:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        original["id"] = self._generate_id()
        original["name"] = new_name or f"{original['name']} (Copy)"
        original["created_at"] = datetime.now().isoformat()
        original["updated_at"] = datetime.now().isoformat()
        
        filepath = self._workflow_path(original["id"])
        with open(filepath, 'w') as f:
            json.dump(original, f, indent=2)
        
        return original
    
    def _generate_id(self) -> str:
        """Generate a unique workflow ID"""
        import uuid
        return str(uuid.uuid4())
