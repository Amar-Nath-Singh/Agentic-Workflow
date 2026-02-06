from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from app.models.execution import LLMMessage
from app.core.llm_client import LLMClient, OpenAICompatibleClient
from app.core.tool_engine import ToolEngine
from app.config import DEFAULT_MODEL, DEFAULT_TEMPERATURE, MAX_TOOL_ROUNDS


@dataclass
class AgentConfig:
    name: str
    system_prompt: str
    model: str = DEFAULT_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    max_tokens: Optional[int] = None
    allowed_tools: List[str] = field(default_factory=list)


class Agent:
    """Custom Agent with tool calling support"""
    
    def __init__(
        self,
        config: AgentConfig,
        llm_client: LLMClient,
        tool_engine: ToolEngine
    ):
        self.config = config
        self.llm = llm_client
        self.tool_engine = tool_engine
        self.message_history: List[LLMMessage] = []
    
    def _build_system_message(self, context: Dict[str, Any]) -> str:
        """Build system message with context variables"""
        system_prompt = self.config.system_prompt
        
        if context.get("variables"):
            for key, value in context["variables"].items():
                placeholder = f"${{{key}}}"
                system_prompt = system_prompt.replace(placeholder, str(value))
        
        return system_prompt
    
    def _build_messages(
        self,
        context: Dict[str, Any],
        task_description: Optional[str] = None
    ) -> List[LLMMessage]:
        """Build messages for LLM call"""
        messages = []
        
        # System message
        system_content = self._build_system_message(context)
        messages.append(LLMMessage(role="system", content=system_content))
        
        # Task message for sub-agents
        if task_description:
            messages.append(LLMMessage(role="user", content=f"Task: {task_description}"))
        
        # Add context input if available
        if context.get("input") and not task_description:
            input_str = str(context["input"])
            messages.append(LLMMessage(role="user", content=input_str))
        
        return messages
    
    async def run(
        self,
        context: Dict[str, Any],
        max_tool_rounds: int = MAX_TOOL_ROUNDS,
        task_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Run agent with tool calling"""
        
        messages = self._build_messages(context, task_description)
        tool_rounds = 0
        all_tool_results = {}
        final_response = ""
        
        while tool_rounds < max_tool_rounds:
            # Get LLM response
            response_data = await self.llm.chat_completion_sync(
                messages=messages,
                model=self.config.model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            # Extract content
            if "choices" in response_data:
                content = response_data["choices"][0]["message"]["content"]
            else:
                content = str(response_data)
            
            # Add assistant message
            assistant_msg = LLMMessage(
                role="assistant",
                content=content,
                name=self.config.name
            )
            messages.append(assistant_msg)
            
            # Parse tool calls from response
            tool_result = await self.tool_engine.execute_tool_calls(
                content,
                shared_object=context.get("shared_object", {})
            )
            
            # Update response (cleaned of tool markers)
            content = tool_result["response"]
            final_response = content
            
            # Check for tool calls
            if tool_result.get("has_tools"):
                all_tool_results.update(tool_result["tool_results"])
                
                # Execute tool calls and add results to messages
                for tool_name, result in tool_result["tool_results"].items():
                    if result.get("success"):
                        tool_msg = LLMMessage(
                            role="tool",
                            content=json.dumps(result.get("result", {})),
                            name=tool_name
                        )
                    else:
                        tool_msg = LLMMessage(
                            role="tool",
                            content=f"Error: {result.get('error', 'Unknown error')}",
                            name=tool_name
                        )
                    messages.append(tool_msg)
                
                tool_rounds += 1
                continue
            else:
                # No more tool calls, agent is done
                break
        
        # Build result
        result = {
            "response": final_response,
            "message_history": [m.to_dict() for m in messages],
            "tool_calls_made": list(all_tool_results.keys()),
            "tool_results": all_tool_results,
            "tool_rounds": tool_rounds
        }
        
        # Store in message history for main workflow
        self.message_history = messages
        
        return result
    
    def reset_history(self):
        """Clear message history"""
        self.message_history = []


import json
