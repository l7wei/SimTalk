# Multi-Agent Chat API Documentation

## Overview

This is a comprehensive REST API for managing multi-agent chat sessions with AI agents. The API allows you to:

- Create and manage chat sessions
- Add preset or custom AI agents to sessions
- Auto-generate agents based on themes
- Send messages and get agent responses
- Manage conversation history

## Base URL

```
http://localhost:8000
```

## Quick Start

### 1. Start the API Server

```bash
cd /home/runner/work/hackthon/hackthon
python -m api.main
```

Or using uvicorn:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Create a Chat Session

```bash
curl -X POST http://localhost:8000/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Chat Room",
    "language": "zh"
  }'
```

Response:
```json
{
  "session_id": "abc-123-def",
  "name": "My Chat Room",
  "created_at": "2024-01-01T00:00:00",
  "active": true,
  "language": "zh",
  "metadata": {}
}
```

### 3. Add Agents to Session

#### Add a Preset Agent

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/agents/preset \
  -H "Content-Type: application/json" \
  -d '{
    "preset_name": "davinci",
    "model_name": "gpt-3.5-turbo"
  }'
```

#### Create Custom Agent

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/agents/custom \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Einstein",
    "role": "Theoretical Physicist",
    "personality_traits": "curious, brilliant, thoughtful",
    "speaking_style": "Uses thought experiments and analogies",
    "background": "Famous physicist known for relativity theory"
  }'
```

#### Auto-Generate Agents by Theme

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/agents/create \
  -H "Content-Type: application/json" \
  -d '{
    "theme": "Star Wars characters",
    "count": 3
  }'
```

### 4. Send Messages and Get Responses

#### Send a Message

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "User",
    "content": "What is the meaning of creativity?",
    "is_human": true
  }'
```

#### Get Agent Response

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/chat/agent-response \
  -H "Content-Type: application/json" \
  -d '{
    "agent_name": "Leonardo da Vinci"
  }'
```

#### Get All Agents' Responses (Conversation Round)

```bash
curl -X POST http://localhost:8000/sessions/abc-123-def/chat/round
```

### 5. View Conversation History

```bash
curl http://localhost:8000/sessions/abc-123-def/chat/history?count=10
```

## API Endpoints

### Session Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sessions` | Create a new chat session |
| GET | `/sessions` | List all sessions |
| GET | `/sessions/{session_id}` | Get session details |
| DELETE | `/sessions/{session_id}` | Delete a session |

### Agent Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/presets` | List all available preset agents |
| POST | `/sessions/{session_id}/agents/preset` | Add preset agent to session |
| POST | `/sessions/{session_id}/agents/custom` | Add custom agent to session |
| POST | `/sessions/{session_id}/agents/create` | Auto-create agents by theme |
| GET | `/sessions/{session_id}/agents` | List agents in session |
| DELETE | `/sessions/{session_id}/agents/{agent_name}` | Remove agent from session |

### Chat/Conversation

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sessions/{session_id}/chat/message` | Send a message |
| POST | `/sessions/{session_id}/chat/agent-response` | Get specific agent's response |
| POST | `/sessions/{session_id}/chat/round` | Get all agents' responses |
| GET | `/sessions/{session_id}/chat/history` | Get conversation history |
| DELETE | `/sessions/{session_id}/chat/history` | Clear conversation history |

### Utility

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/docs` | Interactive API documentation |
| GET | `/redoc` | ReDoc API documentation |

## Available Preset Agents

- `davinci` - Leonardo da Vinci (Renaissance polymath)
- `michelangelo` - Michelangelo (Renaissance sculptor and painter)
- `engineer` - Alex Chen (Senior Software Engineer)
- `designer` - Maya Rodriguez (UX/UI Designer)
- `product_manager` - Jordan Kim (Product Manager)

## Supported Languages

- `en` - English
- `zh` - 中文 (Traditional Chinese)
- `ja` - 日本語 (Japanese)
- `es` - Español (Spanish)
- `fr` - Français (French)

## Example Use Cases

### 1. Team Brainstorming Session

```python
import requests

# Create session
session = requests.post("http://localhost:8000/sessions", json={
    "name": "Product Brainstorming",
    "language": "en"
}).json()
session_id = session["session_id"]

# Add team members
for preset in ["engineer", "designer", "product_manager"]:
    requests.post(f"http://localhost:8000/sessions/{session_id}/agents/preset", 
                  json={"preset_name": preset})

# Start discussion
requests.post(f"http://localhost:8000/sessions/{session_id}/chat/message", json={
    "sender": "User",
    "content": "How can we improve our app's user experience?",
    "is_human": True
})

# Get all agents to discuss
responses = requests.post(f"http://localhost:8000/sessions/{session_id}/chat/round").json()
for resp in responses:
    print(f"{resp['agent_name']}: {resp['content']}")
```

### 2. Historical Debate

```python
# Create session with custom theme
session = requests.post("http://localhost:8000/sessions", json={
    "name": "Historical Philosophers",
    "language": "en"
}).json()
session_id = session["session_id"]

# Auto-create historical agents
agents = requests.post(f"http://localhost:8000/sessions/{session_id}/agents/create", json={
    "theme": "Ancient Greek philosophers",
    "count": 3
}).json()

# Start philosophical discussion
requests.post(f"http://localhost:8000/sessions/{session_id}/chat/message", json={
    "sender": "User",
    "content": "What is the nature of reality?",
    "is_human": True
})

# Get responses
responses = requests.post(f"http://localhost:8000/sessions/{session_id}/chat/round").json()
```

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI documentation where you can test all endpoints directly.

## Error Handling

All errors return a JSON response with `detail` field:

```json
{
  "detail": "Session 'invalid-id' not found"
}
```

Common HTTP status codes:
- `200` - Success
- `201` - Created
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error

## Environment Variables

Required environment variables (create a `.env` file):

```env
OPENAI_API_KEY=your-openai-api-key-here
MODEL_NAME=gpt-3.5-turbo
```

## Architecture

```
┌─────────────────┐
│   FastAPI App   │
├─────────────────┤
│  API Endpoints  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Service Layer  │
├─────────────────┤
│ - Session Mgmt  │
│ - Agent Service │
│ - Chat Service  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Core Module   │
├─────────────────┤
│ - Agent         │
│ - GroupChat     │
│ - Models        │
└─────────────────┘
```

## Extension Points

The API is designed for extensibility:

1. **Custom LLM Backends**: Modify `core/agent.py` to support different LLMs
2. **Persistent Storage**: Implement database adapters in service layer
3. **WebSocket Support**: Add real-time chat endpoints
4. **Authentication**: Add middleware for user authentication
5. **Rate Limiting**: Add rate limiting middleware
6. **Caching**: Implement caching for agent responses
7. **Streaming Responses**: Add SSE for streaming agent responses

## Next Steps

- Add WebSocket support for real-time updates
- Implement persistent storage (database integration)
- Add authentication and authorization
- Add rate limiting and quota management
- Implement conversation streaming
- Add agent memory and context persistence
- Support for multiple LLM providers (Anthropic, Google, etc.)
