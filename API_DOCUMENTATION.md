# Multi-Agent Chat API Documentation

## Overview

The Multi-Agent Chat API provides a comprehensive RESTful interface and WebSocket support for managing multi-agent conversations. This API enables you to create, manage, and interact with AI agents in a conversational environment.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. In production, implement proper authentication and authorization mechanisms.

## API Endpoints

### Health & Info

#### GET /health
Health check endpoint to verify API status.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00",
  "services": {
    "api": "running",
    "openai": "configured"
  }
}
```

#### GET /
Get API information and available endpoints.

---

### Session Management

Sessions allow you to manage isolated conversation contexts. Each session has its own agents and conversation history.

#### POST /sessions
Create a new chat session.

**Parameters:**
- `session_id` (query, optional): Session identifier (default: "default")

**Request Body:**
```json
{
  "name": "My Chat Session",
  "language": "zh"
}
```

**Response:**
```json
{
  "name": "My Chat Session",
  "agent_count": 0,
  "message_count": 0,
  "language": "zh"
}
```

#### GET /sessions/{session_id}
Get session information.

**Response:**
```json
{
  "name": "Session-abc123",
  "agent_count": 3,
  "message_count": 15,
  "language": "zh"
}
```

#### DELETE /sessions/{session_id}
Delete a chat session and all associated data.

---

### Agent Management

#### GET /agents/presets/list
List all available predefined agent personalities.

**Response:**
```json
{
  "presets": {
    "davinci": {
      "name": "Leonardo da Vinci",
      "role": "Renaissance polymath",
      "personality_traits": "curious, innovative, observant...",
      "speaking_style": "Thoughtful and inquisitive...",
      "background": "Italian Renaissance artist..."
    },
    "engineer": { ... },
    ...
  }
}
```

#### POST /agents/preset
Create an agent from a predefined preset.

**Parameters:**
- `session_id` (query, optional): Session identifier

**Request Body:**
```json
{
  "preset_name": "davinci",
  "language": "zh"
}
```

**Response:**
```json
{
  "name": "Leonardo da Vinci",
  "role": "Renaissance polymath",
  "personality_traits": "curious, innovative, observant...",
  "speaking_style": "Thoughtful and inquisitive...",
  "background": "Italian Renaissance artist...",
  "language": "zh"
}
```

**Available Presets:**
- `davinci` - Leonardo da Vinci
- `michelangelo` - Michelangelo
- `engineer` - Alex Chen (Software Engineer)
- `designer` - Maya Rodriguez (UX/UI Designer)
- `product_manager` - Jordan Kim (Product Manager)

#### POST /agents/custom
Create a custom agent with specified attributes.

**Request Body:**
```json
{
  "name": "Socrates",
  "role": "Ancient Greek Philosopher",
  "personality_traits": "questioning, wise, humble, dialectical",
  "speaking_style": "Uses Socratic method, asks probing questions",
  "background": "Classical Greek philosopher, credited as founder of Western philosophy",
  "language": "zh"
}
```

#### POST /agents/theme
Auto-create multiple agents based on a theme using AI.

**Request Body:**
```json
{
  "theme": "Greek philosophers",
  "count": 3,
  "language": "zh"
}
```

**Response:**
```json
{
  "agents": [
    {
      "name": "Socrates",
      "role": "Philosopher",
      ...
    },
    {
      "name": "Plato",
      "role": "Philosopher",
      ...
    },
    {
      "name": "Aristotle",
      "role": "Philosopher",
      ...
    }
  ],
  "total": 3
}
```

#### GET /agents
List all agents in the session.

**Parameters:**
- `session_id` (query, optional): Session identifier

**Response:**
```json
{
  "agents": [
    {
      "name": "Leonardo da Vinci",
      "role": "Renaissance polymath",
      ...
    }
  ],
  "total": 1
}
```

#### GET /agents/{agent_name}
Get information about a specific agent.

#### DELETE /agents/{agent_name}
Remove an agent from the session.

---

### Messages & Conversation

#### POST /messages
Add a message to the conversation.

**Request Body:**
```json
{
  "sender": "User",
  "content": "What is creativity?",
  "is_human": true
}
```

**Response:**
```json
{
  "sender": "User",
  "content": "What is creativity?",
  "timestamp": "2024-01-01T12:00:00",
  "is_human": true
}
```

#### GET /messages
Get recent messages from the conversation.

**Parameters:**
- `session_id` (query, optional): Session identifier
- `limit` (query, optional): Number of messages to retrieve (default: 10)

**Response:**
```json
{
  "messages": [
    {
      "sender": "User",
      "content": "What is creativity?",
      "timestamp": "2024-01-01T12:00:00",
      "is_human": true
    },
    {
      "sender": "Leonardo da Vinci",
      "content": "Creativity is the bridge between imagination and reality...",
      "timestamp": "2024-01-01T12:00:05",
      "is_human": false
    }
  ],
  "total": 2
}
```

#### DELETE /messages
Clear all conversation history.

#### POST /agents/{agent_name}/respond
Get a response from a specific agent based on conversation history.

**Response:**
```json
{
  "agent_name": "Leonardo da Vinci",
  "response": "Creativity is the bridge between imagination and reality...",
  "timestamp": "2024-01-01T12:00:05"
}
```

#### POST /conversation/round
Run a conversation round with all or specified agents.

**Request Body:**
```json
{
  "mentioned_agents": ["Leonardo da Vinci", "Michelangelo"],
  "rounds": 1
}
```

**Response:**
```json
{
  "responses": [
    {
      "agent_name": "Leonardo da Vinci",
      "response": "...",
      "timestamp": "2024-01-01T12:00:05"
    },
    {
      "agent_name": "Michelangelo",
      "response": "...",
      "timestamp": "2024-01-01T12:00:10"
    }
  ]
}
```

#### POST /conversation/auto
Run automatic conversation mode where agents discuss among themselves.

**Request Body:**
```json
{
  "rounds": 3,
  "mentioned_agents": null,
  "username": "User"
}
```

---

### Language Management

#### POST /language
Set the language for all agents in the session.

**Request Body:**
```json
{
  "language": "zh"
}
```

**Supported Languages:**
- `en` - English
- `zh` - Traditional Chinese (繁體中文)
- `ja` - Japanese (日本語)
- `es` - Spanish (Español)
- `fr` - French (Français)

**Response:**
```json
{
  "language": "zh",
  "message": "Language set to zh for all agents"
}
```

---

### WebSocket Real-time Chat

#### WS /ws/{session_id}
WebSocket endpoint for real-time bidirectional communication.

**Client -> Server Message Types:**

1. **User Message:**
```json
{
  "type": "message",
  "sender": "User",
  "content": "Hello agents!",
  "mentioned_agents": ["Leonardo da Vinci"]
}
```

2. **Command:**
```json
{
  "type": "command",
  "content": "/agents"
}
```

**Server -> Client Message Types:**

1. **User Message Echo:**
```json
{
  "type": "user_message",
  "sender": "User",
  "content": "Hello agents!",
  "timestamp": "2024-01-01T12:00:00",
  "is_human": true
}
```

2. **Agent Response:**
```json
{
  "type": "agent_response",
  "sender": "Leonardo da Vinci",
  "content": "Greetings! How may I assist you?",
  "timestamp": "2024-01-01T12:00:05",
  "is_human": false
}
```

3. **System Message:**
```json
{
  "type": "system",
  "content": "Conversation history cleared",
  "timestamp": "2024-01-01T12:00:00"
}
```

4. **Error:**
```json
{
  "type": "error",
  "content": "Error: Agent not found",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Usage Examples

### Python Example

```python
import requests

# Base URL
BASE_URL = "http://localhost:8000"

# Create a preset agent
response = requests.post(
    f"{BASE_URL}/agents/preset",
    params={"session_id": "my-session"},
    json={
        "preset_name": "davinci",
        "language": "zh"
    }
)
print(response.json())

# Add a user message
response = requests.post(
    f"{BASE_URL}/messages",
    params={"session_id": "my-session"},
    json={
        "sender": "User",
        "content": "What is creativity?",
        "is_human": True
    }
)

# Get agent response
response = requests.post(
    f"{BASE_URL}/agents/Leonardo da Vinci/respond",
    params={"session_id": "my-session"}
)
print(response.json())

# Run auto conversation
response = requests.post(
    f"{BASE_URL}/conversation/auto",
    params={"session_id": "my-session"},
    json={
        "rounds": 3,
        "username": "User"
    }
)
print(response.json())
```

### JavaScript WebSocket Example

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/my-session');

ws.onopen = () => {
    console.log('Connected to Multi-Agent Chat');
    
    // Send a message
    ws.send(JSON.stringify({
        type: 'message',
        sender: 'User',
        content: 'Hello agents!',
        mentioned_agents: ['Leonardo da Vinci']
    }));
};

ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log(`[${data.type}] ${data.sender}: ${data.content}`);
};

ws.onerror = (error) => {
    console.error('WebSocket error:', error);
};

ws.onclose = () => {
    console.log('Disconnected from Multi-Agent Chat');
};
```

### cURL Examples

```bash
# Create an agent from preset
curl -X POST "http://localhost:8000/agents/preset?session_id=test" \
  -H "Content-Type: application/json" \
  -d '{"preset_name": "davinci", "language": "zh"}'

# Create custom agent
curl -X POST "http://localhost:8000/agents/custom?session_id=test" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Einstein",
    "role": "Theoretical Physicist",
    "personality_traits": "curious, imaginative, thoughtful",
    "speaking_style": "Uses thought experiments and analogies",
    "language": "en"
  }'

# Add message
curl -X POST "http://localhost:8000/messages?session_id=test" \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "User",
    "content": "What is time?",
    "is_human": true
  }'

# Get agent response
curl -X POST "http://localhost:8000/agents/Einstein/respond?session_id=test"

# List all agents
curl "http://localhost:8000/agents?session_id=test"

# Get conversation history
curl "http://localhost:8000/messages?session_id=test&limit=20"
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK` - Successful request
- `201 Created` - Resource created successfully
- `400 Bad Request` - Invalid request parameters
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

Error response format:
```json
{
  "detail": "Error message here"
}
```

---

## Rate Limiting & Best Practices

1. **API Key Management**: Store OpenAI API key in `.env` file
2. **Session Management**: Use unique session IDs for different conversations
3. **Error Handling**: Always check response status codes
4. **WebSocket**: Implement reconnection logic for production use
5. **Rate Limiting**: Be mindful of OpenAI API rate limits

---

## Advanced Features

### Multi-Session Support
You can run multiple independent chat sessions simultaneously by using different `session_id` parameters.

### Auto-Conversation Mode
Agents can autonomously discuss topics among themselves, creating dynamic and engaging conversations.

### Language Switching
Change the language of all agents dynamically during a session.

### Theme-based Agent Creation
Use AI to automatically generate contextually appropriate agents for any theme.

---

## Next Steps

1. Explore the interactive API documentation at `/docs`
2. Try the ReDoc documentation at `/redoc`
3. Implement authentication for production use
4. Add rate limiting and caching
5. Integrate with frontend applications
6. Add database persistence for sessions and history
