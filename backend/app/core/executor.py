import uuid
import time
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.models.execution import (
    ExecutionContext, ExecutionState, ExecutionStep, ExecutionStatus
)
from app.models.workflow import NodeType
from app.core.agent import Agent, AgentConfig
from app.core.llm_client import OpenAICompatibleClient
from app.core.tool_engine import ToolEngine
from app.services.storage import WorkflowStorage
from app.services.websocket_manager import WebSocketManager


class WorkflowExecutor:
    """Executes workflows node by node"""
    
    def __init__(
        self,
        llm_client: OpenAICompatibleClient,
        tool_engine: ToolEngine,
        storage: WorkflowStorage
    ):
        self.llm = llm_client
        self.tool_engine = tool_engine
        self.storage = storage
        self.ws_manager: Optional[WebSocketManager] = None
    
    def set_websocket_manager(self, ws_manager: WebSocketManager):
        """Enable real-time updates"""
        self.ws_manager = ws_manager
    
    async def execute_workflow(
        self,
        workflow_id: str,
        input_data: Dict[str, Any] = None,
        workflow: Dict = None
    ) -> ExecutionState:
        """Execute a complete workflow"""
        
        if workflow is None:
            workflow = self.storage.get_workflow(workflow_id)
        
        if not workflow:
            raise ValueError(f"Workflow not found: {workflow_id}")
        
        execution_id = str(uuid.uuid4())
        
        context = ExecutionContext(
            input=input_data or {},
            shared_object=self._extract_shared_object(workflow),
            variables={},
            tool_results={},
            subagent_outputs={},
            execution_log=[]
        )
        
        state = ExecutionState(
            workflow_id=workflow_id,
            execution_id=execution_id,
            status=ExecutionStatus.RUNNING,
            context=context,
            started_at=datetime.now()
        )
        
        node_map = {n["id"]: n for n in workflow["nodes"]}
        edge_map = self._build_edge_map(workflow["edges"])
        
        await self._send_ws_message({
            "type": "started",
            "execution_id": execution_id,
            "workflow_id": workflow_id
        })
        
        start_node = self._find_start_node(workflow["nodes"])
        
        if not start_node:
            state.status = ExecutionStatus.FAILED
            state.context.execution_log.append({
                "error": "No start node found",
                "timestamp": datetime.now().isoformat()
            })
            await self._send_ws_message({
                "type": "failed",
                "execution_id": execution_id,
                "error": "No start node found"
            })
            return state
        
        current_node = start_node
        
        try:
            while current_node and state.status == ExecutionStatus.RUNNING:
                state.context.current_node_id = current_node["id"]
                
                step = await self._execute_node(
                    current_node, node_map, edge_map, context, execution_id
                )
                state.steps.append(step)
                
                await self._send_ws_message({
                    "type": "node_completed",
                    "execution_id": execution_id,
                    "node_id": current_node["id"],
                    "node_type": current_node["type"],
                    "node_label": current_node["data"]["label"],
                    "status": step.status.value,
                    "output": step.output,
                    "error": step.error
                })
                
                if step.status == ExecutionStatus.FAILED:
                    state.status = ExecutionStatus.FAILED
                    break
                
                next_node_id = self._get_next_node(
                    current_node["id"], edge_map, context
                )
                
                if next_node_id:
                    current_node = node_map.get(next_node_id)
                else:
                    if current_node["type"] == NodeType.END:
                        state.status = ExecutionStatus.COMPLETED
                    else:
                        state.status = ExecutionStatus.COMPLETED
        
        except Exception as e:
            state.status = ExecutionStatus.FAILED
            error_msg = str(e)
            state.context.execution_log.append({
                "error": error_msg,
                "timestamp": datetime.now().isoformat()
            })
            await self._send_ws_message({
                "type": "failed",
                "execution_id": execution_id,
                "error": error_msg
            })
        
        state.completed_at = datetime.now()
        
        await self._send_ws_message({
            "type": "completed",
            "execution_id": execution_id,
            "status": state.status.value,
            "output": context.output,
            "steps_count": len(state.steps)
        })
        
        return state
    
    async def _execute_node(
        self,
        node: Dict,
        node_map: Dict,
        edge_map: Dict,
        context: ExecutionContext,
        execution_id: str
    ) -> ExecutionStep:
        
        import time as time_module
        start_time = time_module.time()
        
        step = ExecutionStep(
            node_id=node["id"],
            node_type=node["type"],
            node_label=node["data"]["label"],
            status=ExecutionStatus.RUNNING,
            input_summary={
                "input": context.input,
                "variables_count": len(context.variables)
            }
        )
        
        await self._send_ws_message({
            "type": "node_started",
            "execution_id": execution_id,
            "node_id": node["id"],
            "node_type": node["type"],
            "node_label": node["data"]["label"]
        })
        
        try:
            if node["type"] == NodeType.AGENT:
                result = await self._execute_agent(node, context)
            
            elif node["type"] == NodeType.TOOL:
                result = await self._execute_tool(node, context)
            
            elif node["type"] == NodeType.SUBAGENT:
                result = await self._execute_subagent(node, context, execution_id)
            
            elif node["type"] == NodeType.START:
                result = {"message": "Workflow started", "input": context.input}
            
            elif node["type"] == NodeType.END:
                result = {"output": context.output, "message": "Workflow completed"}
            
            else:
                result = {"error": f"Unknown node type: {node['type']}"}
            
            step.output = result
            step.status = ExecutionStatus.COMPLETED
            
            self._update_context(context, node, result)
        
        except Exception as e:
            step.error = str(e)
            step.status = ExecutionStatus.FAILED
        
        step.duration_ms = int((time_module.time() - start_time) * 1000)
        return step
    
    async def _execute_agent(
        self,
        node: Dict,
        context: ExecutionContext
    ) -> Dict[str, Any]:
        
        params = node["data"]["params"]
        
        config = AgentConfig(
            name=node["data"]["label"],
            system_prompt=params.get("system_prompt", "You are a helpful agent."),
            model=params.get("model", "gpt-4"),
            temperature=params.get("temperature", 0.7),
            max_tokens=params.get("max_tokens"),
            allowed_tools=params.get("allowed_tools", [])
        )
        
        agent = Agent(config, self.llm, self.tool_engine)
        
        result = await agent.run(context.model_dump())
        
        if result.get("response"):
            result["response"] = self.tool_engine.clean_response(result["response"])
        
        return result
    
    async def _execute_tool(
        self,
        node: Dict,
        context: ExecutionContext
    ) -> Dict[str, Any]:
        
        params = node["data"]["params"]
        tool_name = params.get("tool_name")
        
        resolved_params = self._resolve_params(params, context)
        
        if tool_name not in self.tool_engine.tool_registry:
            return {"error": f"Unknown tool: {tool_name}"}
        
        result = await self.tool_engine.tool_registry[tool_name](
            **resolved_params,
            shared_object=context.shared_object
        )
        
        return result
    
    async def _execute_subagent(
        self,
        node: Dict,
        context: ExecutionContext,
        parent_execution_id: str
    ) -> Dict[str, Any]:
        
        params = node["data"]["params"]
        sub_workflow_id = params.get("workflow_id")
        
        sub_workflow = self.storage.get_workflow(sub_workflow_id)
        
        if not sub_workflow:
            return {"error": f"Sub-agent workflow not found: {sub_workflow_id}"}
        
        task_description = params.get("task_description", "")
        
        if params.get("input_from_context"):
            context_value = self._resolve_path(
                context.model_dump(), 
                params["input_from_context"]
            )
            if context_value:
                task_description += f"\n\nRelevant context:\n{context_value}"
        
        sub_input = {"input": context.input}
        
        sub_context = ExecutionContext(
            input=sub_input,
            shared_object=context.shared_object,
            variables=context.variables.copy(),
            tool_results={},
            subagent_outputs={},
            execution_log=[]
        )
        
        sub_state = await self.execute_workflow(
            sub_workflow_id,
            sub_input,
            sub_workflow
        )
        
        output_key = params.get("output_to_context", "result")
        result = {
            "subagent_workflow_id": sub_workflow_id,
            "execution_id": sub_state.execution_id,
            "status": sub_state.status.value,
            "output": sub_state.context.output,
            "task_completed": sub_state.status == ExecutionStatus.COMPLETED
        }
        
        if sub_state.status == ExecutionStatus.COMPLETED:
            context.subagent_outputs[f"node.{node['id']}"] = result
        
        return result
    
    def _update_context(
        self,
        context: ExecutionContext,
        node: Dict,
        result: Dict[str, Any]
    ):
        
        context.variables[f"node.{node['id']}"] = result
        
        if "output" in result:
            if isinstance(result["output"], dict):
                context.output.update(result["output"])
            else:
                context.output[f"node_{node['id']}_output"] = result["output"]
        
        if "tool_results" in result:
            for tool_name, tool_result in result["tool_results"].items():
                context.tool_results[f"node.{node['id']}.{tool_name}"] = tool_result
    
    def _resolve_params(
        self,
        params: Dict[str, Any],
        context: ExecutionContext
    ) -> Dict[str, Any]:
        
        resolved = {}
        ctx = context.model_dump()
        
        for key, value in params.items():
            if isinstance(value, str) and value.startswith("${"):
                path = value[2:-1]
                resolved[key] = self._resolve_path(ctx, path)
            else:
                resolved[key] = value
        
        return resolved
    
    def _resolve_path(self, obj: Any, path: str) -> Any:
        
        parts = path.split('.')
        current = obj
        
        for part in parts:
            if isinstance(current, dict) and part in current:
                current = current[part]
            elif hasattr(current, part):
                current = getattr(current, part)
            else:
                return None
        
        return current
    
    def _extract_shared_object(self, workflow: Dict) -> Dict[str, Any]:
        
        if workflow.get("shared_object"):
            shared = workflow["shared_object"]
            result = {}
            
            if shared.get("dc_connection"):
                result["dc_connection"] = shared["dc_connection"]
            
            if shared.get("api_keys"):
                result["api_keys"] = shared["api_keys"]
            
            if shared.get("base_url"):
                result["base_url"] = shared["base_url"]
            
            if shared.get("custom_config"):
                result["custom_config"] = shared["custom_config"]
            
            return result
        
        return {}
    
    def _build_edge_map(self, edges: List[Dict]) -> Dict[str, List[Dict]]:
        
        edge_map = {}
        for edge in edges:
            source = edge["source"]
            target = edge["target"]
            if source not in edge_map:
                edge_map[source] = []
            edge_map[source].append(edge)
        
        return edge_map
    
    def _find_start_node(self, nodes: List[Dict]) -> Optional[Dict]:
        
        for node in nodes:
            if node["type"] == NodeType.START:
                return node
        return None
    
    def _get_next_node(
        self,
        current_id: str,
        edge_map: Dict[str, List[Dict]],
        context: ExecutionContext
    ) -> Optional[str]:
        
        outgoing = edge_map.get(current_id, [])
        
        if not outgoing:
            return None
        
        return outgoing[0]["target"]
    
    async def _send_ws_message(self, message: Dict):
        
        if self.ws_manager:
            await self.ws_manager.broadcast(message)
