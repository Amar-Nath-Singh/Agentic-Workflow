from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import CORS_ORIGINS, HOST, PORT
from app.api import workflows_router, execute_router, websocket_router
from app.api.execute import set_executor
from app.core.llm_client import OpenAICompatibleClient, MockLLMClient
from app.core.tool_engine import ToolEngine
from app.core.executor import WorkflowExecutor
from app.services.storage import WorkflowStorage
from app.services.websocket_manager import WebSocketManager
from app.tools import web_search, http_request, read_file, write_file, list_files, calculator, json_parse, json_format, concat, slice_text


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Initialize components
    storage = WorkflowStorage()
    ws_manager = WebSocketManager()
    
    # Build tool registry
    tool_registry = {
        "web_search": web_search,
        "http_request": http_request,
        "read_file": read_file,
        "write_file": write_file,
        "list_files": list_files,
        "calculator": calculator,
        "json_parse": json_parse,
        "json_format": json_format,
        "concat": concat,
        "slice": slice_text
    }
    tool_engine = ToolEngine(tool_registry)
    
    # Initialize LLM client (use MockLLMClient if no API key)
    llm_client = OpenAICompatibleClient()
    
    # Initialize executor
    executor = WorkflowExecutor(llm_client, tool_engine, storage)
    executor.set_websocket_manager(ws_manager)
    
    # Set executor in execute router
    set_executor(executor)
    
    # Store in app state
    app.state.storage = storage
    app.state.ws_manager = ws_manager
    app.state.tool_engine = tool_engine
    app.state.llm_client = llm_client
    app.state.executor = executor
    
    yield
    
    # Cleanup if needed


# Create FastAPI app
app = FastAPI(
    title="Agent Workflow API",
    description="Build and run AI agent workflows with custom tool calling",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workflows_router, prefix="/api/workflows")
app.include_router(execute_router, prefix="/api/execute")
app.include_router(websocket_router)


@app.get("/")
async def root():
    return {
        "message": "Agent Workflow API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "workflows": "/api/workflows",
            "execute": "/api/execute",
            "websocket": "/api/ws/execute"
        }
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/api/tools")
async def list_tools():
    """List available tools"""
    return {
        "tools": [
            {
                "name": name,
                "description": func.__doc__.split('\n')[0] if func.__doc__ else ""
            }
            for name, func in [
                ("web_search", web_search),
                ("http_request", http_request),
                ("read_file", read_file),
                ("write_file", write_file),
                ("list_files", list_files),
                ("calculator", calculator),
                ("json_parse", json_parse),
                ("json_format", json_format),
                ("concat", concat),
                ("slice", slice_text)
            ]
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)
