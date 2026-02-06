# AGENTS.md - Agentic Workflow Editor

This document provides guidelines for agents working on this codebase.

## Project Overview

A full-stack AI agent workflow builder with:
- **Frontend**: React 18 + Vite + React Flow + Zustand + Tailwind CSS
- **Backend**: Python FastAPI with custom agent framework
- **Features**: Visual node editor, agent with tool calling, sub-agent delegation, real-time execution logs

## Architecture

```
Frontend (React) ←→ FastAPI Backend (Python)
                              ↓
                    Custom Agent Framework
                              ↓
                    Tool Registry + LLM Client
```

## Build Commands

### Frontend (runs on port 3000)
```bash
cd frontend
npm install
npm run dev              # Development
npm run build            # Production build
npm run preview          # Preview production build
```

### Backend (runs on port 3001)
```bash
cd backend
pip install -r requirements.txt  # Install Python dependencies
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 3001  # Development

# Or using the main script
python app/main.py
```

### Running Both
```bash
# Terminal 1: Backend
cd backend && python -m uvicorn app.main:app --reload --port 3001

# Terminal 2: Frontend
cd frontend && npm run dev
```

### Configuration

Create `.env` in backend directory:
```env
LLM_API_URL=https://your-llm-api.com/v1/chat/completions
LLM_API_KEY=your-api-key
HOST=0.0.0.0
PORT=3001
CORS_ORIGINS=http://localhost:3000
```

## Node Types

| Type | Color | Icon | Description | Handles |
|------|-------|------|-------------|---------|
| Start | Green | ▶ | Workflow entry point | Output (→ Agent only) |
| Agent | Blue | 🤖 | AI agent with LLM + tools | Input (← Start), Outputs: →End, →Tool, →Sub-Agent |
| Sub-Agent | Indigo | 👥 | Delegates to another workflow | Input (← Agent), Outputs: →End, →Tool |
| Tool | Emerald | 🔧 | Direct tool invocation by agent/sub-agent | Input only (← Agent/Sub-Agent) |
| End | Red | ⏹ | Workflow termination | Input only (← Agent only) |

## Valid Connections

```
Start → Agent

Agent → End
Agent → Tool
Agent → Sub-Agent

Sub-Agent → End
Sub-Agent → Tool

Tool (no outputs - invoked via {{TOOL:...}} syntax)
```

## Tool Syntax

Agents use `{{TOOL:toolName:param=value}}` syntax for tool calls:

```
{{TOOL:web_search:query=weather in Paris}}
{{TOOL:calculator:expression=2+5*3}}
{{TOOL:read_file:path=/data/input.txt}}
```

## Available Tools

| Tool | Parameters | Description |
|------|------------|-------------|
| `web_search` | query | Search the web |
| `http_request` | url, method, headers, body | Make HTTP requests |
| `read_file` | path | Read file contents |
| `write_file` | path, content | Write to a file |
| `list_files` | path | List directory contents |
| `calculator` | expression | Evaluate math |
| `json_parse` | json_string | Parse JSON |
| `json_format` | data | Format object as JSON |
| `concat` | strings, separator | Concatenate strings |
| `slice` | text, start, end | Extract substring |

## Code Style Guidelines

### JavaScript/React (Frontend)

**Imports**:
```javascript
import React from 'react';
import { useWorkflowStore } from '../store/workflowStore';
import { PanelLeft } from 'lucide-react';
```

**Naming**:
- Components: PascalCase (Header.jsx)
- Variables/functions: camelCase (addNode, executionState)
- Constants: SCREAMING_SNAKE_CASE
- File names: kebab-case (except components)

**State Management (Zustand)**:
```javascript
const useWorkflowStore = create((set, get) => ({
  nodes: [],
  edges: [],
  isRunning: false,
  
  addNode: (type, position) => {
    set(state => ({ nodes: [...state.nodes, newNode] }));
  }
}));
```

### Python (Backend)

**Imports**:
```python
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any
```

**Naming**:
- Classes: PascalCase (WorkflowExecutor, AgentConfig)
- Functions/variables: snake_case (execute_workflow, shared_object)
- Constants: UPPER_SNAKE_CASE

**Async/Await**:
```python
async def execute_workflow(workflow_id: str) -> Dict[str, Any]:
    result = await executor.run(workflow_id)
    return result
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/workflows/` | List all workflows |
| GET | `/api/workflows/{id}` | Get a specific workflow |
| POST | `/api/workflows/` | Create a workflow |
| PUT | `/api/workflows/{id}` | Update a workflow |
| DELETE | `/api/workflows/{id}` | Delete a workflow |
| POST | `/api/execute/` | Execute a workflow |
| GET | `/api/tools` | List available tools |
| WS | `/api/ws/execute` | Real-time execution logs |

## Workflow Data Structure

```json
{
  "id": "workflow-id",
  "name": "My Workflow",
  "shared_object": {
    "api_keys": {},
    "custom_config": {}
  },
  "nodes": [
    {
      "id": "node-id",
      "type": "default",
      "data": {
        "label": "Agent Name",
        "node_type": "agent",
        "params": {
          "model": "gpt-4",
          "system_prompt": "You are a helpful assistant.",
          "temperature": 0.7,
          "allowed_tools": ["web_search", "calculator"]
        }
      },
      "position": { "x": 100, "y": 100 }
    }
  ],
  "edges": [
    { "id": "e1-2", "source": "start-1", "target": "agent-1" }
  ]
}
```

## Context Passing

- **Shared Messages**: All main workflow agents share the same message history
- **Shared Object**: Static config accessible to all tools (API keys, DC connector, etc.)
- **Sub-Agents**: Isolated execution with task delegation

## Important Constraints

- No authentication required
- Workflows stored as JSON in `backend/workflows/`
- No cloud features - local development only
- Configure LLM API in `backend/.env`
- WebSocket for real-time execution updates
- Clean up node_modules and __pycache__ before committing
