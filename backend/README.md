# Agent Workflow Backend

A FastAPI-based backend for building and running AI agent workflows with custom tool calling.

## Features

- **Custom LLM Framework**: OpenAI-compatible chat completion API support
- **Tool Calling Engine**: Parse and execute `{{TOOL:toolName:param=value}}` syntax
- **Agent Execution**: Agents with isolated message history, tool access, and sub-agent support
- **Sub-Agents**: Execute nested workflows with task delegation
- **Shared Object**: Global configuration accessible to all tools
- **Real-time Updates**: WebSocket support for execution progress
- **JSON Workflow Storage**: Save and load workflows as JSON files

## Installation

```bash
cd backend
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the backend directory:

```env
# LLM API Configuration
LLM_API_URL=https://your-llm-api.com/v1/chat/completions
LLM_API_KEY=your-api-key

# Server Configuration
HOST=0.0.0.0
PORT=3001
CORS_ORIGINS=http://localhost:3000
```

## Running the Server

```bash
# Development
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 3001

# Production
python app/main.py
```

## API Endpoints

### Workflows

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/workflows/` | List all workflows |
| GET | `/api/workflows/{id}` | Get a specific workflow |
| POST | `/api/workflows/` | Create a new workflow |
| PUT | `/api/workflows/{id}` | Update a workflow |
| DELETE | `/api/workflows/{id}` | Delete a workflow |
| POST | `/api/workflows/{id}/duplicate` | Duplicate a workflow |

### Execution

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/execute/` | Execute a workflow |

**Execute Request:**
```json
{
  "workflow_id": "workflow-id",
  "input_data": { "query": "search term" }
}
```

### WebSocket

Connect to `/ws/execute` for real-time execution updates.

### Tools

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tools` | List available tools |

## Tool Syntax

Agents can call tools using the `{{TOOL:toolName:param=value}}` syntax:

```
{{TOOL:web_search:query=weather in Paris}}
{{TOOL:calculator:expression=2+5*3}}
{{TOOL:read_file:path=/data/input.txt}}
{{TOOL:write_file:path=/data/output.txt,content=Hello World}}
```

## Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `web_search` | Search the web | `query` (required) |
| `http_request` | Make HTTP requests | `url`, `method`, `headers`, `body` |
| `read_file` | Read file contents | `path` (required) |
| `write_file` | Write to a file | `path` (required), `content` (required) |
| `list_files` | List directory contents | `path` (optional, default ".") |
| `calculator` | Evaluate math expressions | `expression` (required) |
| `json_parse` | Parse JSON string | `json_string` (required) |
| `json_format` | Format object as JSON | `data` (required) |
| `concat` | Concatenate strings | `strings` (required), `separator` |
| `slice` | Extract substring | `text` (required), `start`, `end` |

## Workflow Structure

```json
{
  "id": "workflow-id",
  "name": "My Workflow",
  "description": "Description",
  "shared_object": {
    "dc_connection": null,
    "api_keys": {},
    "base_url": "https://api.example.com",
    "custom_config": {}
  },
  "nodes": [
    {
      "id": "node-1",
      "type": "agent",
      "position": { "x": 100, "y": 100 },
      "data": {
        "label": "Agent Name",
        "node_type": "agent",
        "params": {
          "model": "gpt-4",
          "system_prompt": "You are a helpful assistant.",
          "temperature": 0.7,
          "allowed_tools": ["web_search", "calculator"]
        }
      }
    }
  ],
  "edges": [
    { "id": "e1-2", "source": "start-1", "target": "agent-1" }
  ]
}
```

## Node Types

| Type | Description |
|------|-------------|
| `start` | Workflow entry point |
| `agent` | AI agent with LLM and tool access |
| `subagent` | Delegates to another workflow |
| `tool` | Direct tool execution |
| `end` | Workflow termination |

## Architecture

```
┌─────────────────────────────────────────┐
│              FastAPI Backend              │
├─────────────────────────────────────────┤
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  │
│  │Workflow │  │Execute  │  │WebSocket│  │
│  │  CRUD   │  │ Engine  │  │ Manager │  │
│  └─────────┘  └─────────┘  └─────────┘  │
├─────────────────────────────────────────┤
│  ┌───────────────────────────────────┐   │
│  │      Custom Agent Framework       │   │
│  │  ┌─────┐ ┌──────┐ ┌──────────┐  │   │
│  │  │Agent│ │LLM   │ │Tool Engine│  │   │
│  │  └─────┘ └──────┘ └──────────┘  │   │
│  └───────────────────────────────────┘   │
├─────────────────────────────────────────┤
│  ┌───────────────────────────────────┐   │
│  │            Tool Registry          │   │
│  │ web_search | http | file | data  │   │
│  └───────────────────────────────────┘   │
└─────────────────────────────────────────┘
```

## License

MIT
