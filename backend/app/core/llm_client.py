import json
import httpx
from abc import ABC, abstractmethod
from typing import AsyncIterator, Dict, Any, List, Optional
from dataclasses import dataclass
from app.config import LLM_API_URL, LLM_API_KEY


@dataclass
class LLMMessage:
    role: str
    content: str
    name: Optional[str] = None
    
    def to_dict(self):
        return {
            "role": self.role,
            "content": self.content,
            **( {"name": self.name} if self.name else {} )
        }


class LLMClient(ABC):
    """Abstract base for LLM clients"""
    
    @abstractmethod
    async def chat_completion(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> AsyncIterator[Dict[str, Any]]:
        """Send chat completion request and yield response chunks"""
        pass
    
    @abstractmethod
    async def chat_completion_sync(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Send chat completion request and return complete response"""
        pass


class OpenAICompatibleClient(LLMClient):
    """Client for OpenAI-compatible APIs"""
    
    def __init__(
        self,
        api_url: str = LLM_API_URL,
        api_key: str = LLM_API_KEY
    ):
        self.api_url = api_url
        self.api_key = api_key
    
    async def chat_completion(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> AsyncIterator[Dict[str, Any]]:
        """Stream chat completion from API"""
        
        payload = {
            "model": model,
            "messages": [m.to_dict() for m in messages],
            "temperature": temperature,
            "stream": stream
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.post(
                self.api_url,
                json=payload,
                headers={"Authorization": f"Bearer {self.api_key}"}
            ) as response:
                response.raise_for_status()
                
                if stream:
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            try:
                                yield json.loads(line[6:])
                            except json.JSONDecodeError:
                                continue
                        elif line.strip() == "[DONE]":
                            break
                else:
                    yield await response.json()
    
    async def chat_completion_sync(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get complete chat completion from API"""
        
        async for chunk in self.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=False
        ):
            return chunk
        
        return {"error": "No response received"}


class MockLLMClient(LLMClient):
    """Mock client for testing without API"""
    
    async def chat_completion(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> AsyncIterator[Dict[str, Any]]:
        """Yield mock response"""
        yield {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "This is a mock response. Configure LLM_API_URL and LLM_API_KEY for real responses."
                }
            }],
            "usage": {"total_tokens": 50}
        }
    
    async def chat_completion_sync(
        self,
        messages: List[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """Return mock response"""
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "This is a mock response. Configure LLM_API_URL and LLM_API_KEY for real responses."
                }
            }],
            "usage": {"total_tokens": 50}
        }
