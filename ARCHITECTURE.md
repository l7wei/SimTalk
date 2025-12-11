# Multi-Agent Chat System - Architecture Documentation

## 📁 Project Structure

```
hackthon/
├── core/                           # Core business logic (NEW)
│   ├── __init__.py                # Core module exports
│   ├── models.py                  # Data models (AgentPersonality, ChatMessage, ChatSession)
│   ├── agent.py                   # Agent and AgentCreator classes
│   ├── chat.py                    # GroupChat management
│   └── constants.py               # Shared constants and presets
│
├── api/                            # FastAPI REST API (NEW)
│   ├── __init__.py                # API module exports
│   ├── main.py                    # FastAPI application with all endpoints
│   ├── models.py                  # Pydantic request/response models
│   └── services.py                # Service layer (SessionManager, AgentService, ChatService)
│
├── cli/                            # Command-line interface
│   ├── chat_cli.py                # CLI application (updated to use core/)
│   ├── multi_agent_chat.py        # Legacy file (can be deprecated)
│   └── examples.py                # CLI usage examples
│
├── mongo_api/                      # MongoDB API (existing, for compatibility)
│   ├── main.py                    # MongoDB FastAPI app
│   ├── models.py                  # MongoDB data models
│   ├── database.py                # MongoDB connection
│   └── *_api.py                   # Collection-specific APIs
│
├── api_examples.py                 # API usage examples (NEW)
├── API_DOCUMENTATION.md            # Comprehensive API docs (NEW)
├── ARCHITECTURE.md                 # This file (NEW)
├── README.md                       # Project overview
├── requirements.txt                # Python dependencies
└── .env.example                    # Environment variable template
```

## 🏗️ Architecture Overview

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Interface Layer                     │
├──────────────────────┬──────────────────────────────┤
│   CLI (chat_cli.py)  │  REST API (api/main.py)      │
│   - User interaction │  - HTTP endpoints            │
│   - Display/colors   │  - Request validation        │
│   - Commands         │  - Response formatting       │
└──────────────────────┴──────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│                  Service Layer                       │
├─────────────────────────────────────────────────────┤
│   api/services.py                                    │
│   - ChatSessionManager: Manages chat sessions       │
│   - AgentService: Agent lifecycle management        │
│   - ChatService: Message and conversation handling  │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│                   Core Layer                         │
├─────────────────────────────────────────────────────┤
│   core/                                              │
│   - Agent: AI agent with personality                │
│   - GroupChat: Multi-agent conversation manager     │
│   - AgentCreator: Dynamic agent generation          │
│   - Models: Data structures                         │
│   - Constants: Shared configuration                 │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│                External Services                     │
├─────────────────────────────────────────────────────┤
│   - OpenAI API (via LangChain)                      │
│   - Other LLM providers (extensible)                │
└─────────────────────────────────────────────────────┘
```

## 🔧 Core Components

### core/models.py

**Data Models:**
- `AgentPersonality`: Defines agent characteristics (name, role, traits, style, background)
- `ChatMessage`: Represents a single message with sender, content, timestamp
- `ChatSession`: Session metadata (ID, name, language, creation time)

### core/agent.py

**Agent Management:**
- `Agent`: AI agent with personality, LLM integration, language support
- `AgentCreator`: AI-powered agent generation based on themes
- `create_agent_from_preset()`: Factory function for preset agents

### core/chat.py

**Conversation Management:**
- `GroupChat`: Manages multi-agent conversations
  - Add/remove agents
  - Message history
  - Agent response orchestration

### core/constants.py

**Configuration:**
- Language settings and instructions
- Predefined agent personalities (davinci, michelangelo, engineer, designer, product_manager)
- Conversation parameters (history limits, participation chances)

## 🌐 API Service Layer

### api/services.py

**Service Classes:**

1. **ChatSessionManager**
   - Create/delete sessions
   - Session metadata management
   - Multi-session support

2. **AgentService**
   - Add preset/custom agents
   - Auto-create agents by theme
   - Agent lifecycle in sessions

3. **ChatService**
   - Send messages
   - Get agent responses
   - Conversation rounds
   - History management

### api/models.py

**Pydantic Models for API:**
- Request models: `SessionCreate`, `AgentPersonalityRequest`, `MessageRequest`, etc.
- Response models: `SessionResponse`, `AgentResponse`, `MessageResponse`, etc.
- Error models: `ErrorResponse`, `SuccessResponse`

### api/main.py

**FastAPI Application:**

**Session Endpoints:**
- `POST /sessions` - Create session
- `GET /sessions` - List sessions
- `GET /sessions/{id}` - Get session
- `DELETE /sessions/{id}` - Delete session

**Agent Endpoints:**
- `GET /presets` - List preset agents
- `POST /sessions/{id}/agents/preset` - Add preset agent
- `POST /sessions/{id}/agents/custom` - Add custom agent
- `POST /sessions/{id}/agents/create` - Auto-create agents
- `GET /sessions/{id}/agents` - List agents
- `DELETE /sessions/{id}/agents/{name}` - Remove agent

**Chat Endpoints:**
- `POST /sessions/{id}/chat/message` - Send message
- `POST /sessions/{id}/chat/agent-response` - Get agent response
- `POST /sessions/{id}/chat/round` - Conversation round
- `GET /sessions/{id}/chat/history` - Get history
- `DELETE /sessions/{id}/chat/history` - Clear history

## 🎯 Design Principles

### 1. Separation of Concerns
- **Core**: Pure business logic, no UI/API concerns
- **Service**: Orchestration and session management
- **Interface**: User interaction (CLI or REST API)

### 2. Extensibility
- Easy to add new agent personalities
- Support for multiple LLM backends
- Pluggable storage backends
- Multiple interface options (CLI, REST, WebSocket future)

### 3. Reusability
- Core logic shared between CLI and API
- Service layer provides consistent business logic
- Models are framework-agnostic

### 4. Testability
- Core logic can be tested independently
- Service layer can be mocked
- Clear boundaries between layers

## 🔌 Extension Points

### 1. New LLM Providers

Modify `core/agent.py` to support additional providers:

```python
class Agent:
    def __init__(self, personality, provider="openai", model="gpt-3.5-turbo"):
        if provider == "openai":
            self.llm = ChatOpenAI(model=model)
        elif provider == "anthropic":
            self.llm = ChatAnthropic(model=model)
        # ... more providers
```

### 2. Persistent Storage

Implement storage adapters in service layer:

```python
class DatabaseSessionManager(ChatSessionManager):
    def __init__(self, db_connection):
        self.db = db_connection
    
    def create_session(self, name, language):
        # Save to database
        pass
```

### 3. WebSocket Support

Add real-time endpoints in `api/main.py`:

```python
@app.websocket("/sessions/{session_id}/ws")
async def websocket_endpoint(websocket, session_id):
    # Real-time chat
    pass
```

### 4. Authentication

Add middleware for auth:

```python
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/sessions")
async def create_session(token: str = Depends(oauth2_scheme)):
    # Authenticated endpoint
    pass
```

### 5. Caching

Add caching layer for responses:

```python
from functools import lru_cache

class CachedChatService(ChatService):
    @lru_cache(maxsize=100)
    def get_agent_response(self, session_id, agent_name):
        # Cached responses
        pass
```

## 📊 Data Flow

### Creating a Session and Having a Conversation

```
User Request
    │
    ▼
API Endpoint (/sessions)
    │
    ▼
SessionManager.create_session()
    │
    ├─> Creates GroupChat (core)
    ├─> Creates ChatSession metadata
    └─> Returns session_id
    │
    ▼
API Response (session_id)

─────────────────────────────

User adds Agent
    │
    ▼
API Endpoint (/agents/preset)
    │
    ▼
AgentService.add_preset_agent()
    │
    ├─> Gets PREDEFINED_PERSONALITY
    ├─> Creates Agent instance (core)
    ├─> Sets language
    └─> Adds to GroupChat
    │
    ▼
API Response (agent details)

─────────────────────────────

User sends message
    │
    ▼
API Endpoint (/chat/message)
    │
    ▼
ChatService.send_message()
    │
    ├─> GroupChat.add_message()
    └─> Returns ChatMessage
    │
    ▼
API Response (message)

─────────────────────────────

Get agent response
    │
    ▼
API Endpoint (/chat/agent-response)
    │
    ▼
ChatService.get_agent_response()
    │
    ├─> GroupChat.get_agent_response()
    │   ├─> Agent.generate_response()
    │   │   ├─> Builds context from history
    │   │   └─> Calls LLM (OpenAI)
    │   └─> Adds response to history
    └─> Returns response
    │
    ▼
API Response (agent message)
```

## 🧪 Testing Strategy

### Unit Tests
- Test core models and business logic
- Mock LLM responses
- Test agent personality generation

### Integration Tests
- Test service layer with real core components
- Mock external APIs (OpenAI)

### API Tests
- Test all endpoints
- Validate request/response models
- Test error handling

### End-to-End Tests
- Test complete workflows
- CLI interaction tests
- API usage scenarios

## 🚀 Deployment

### Development
```bash
# API
uvicorn api.main:app --reload

# CLI
python cli/chat_cli.py
```

### Production
```bash
# API with Gunicorn
gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Docker
docker build -t multi-agent-chat .
docker run -p 8000:8000 multi-agent-chat
```

## 🔐 Security Considerations

1. **API Keys**: Store in environment variables, never in code
2. **Input Validation**: Pydantic models validate all inputs
3. **Rate Limiting**: Add rate limiting middleware for API
4. **CORS**: Configure CORS appropriately for production
5. **Authentication**: Implement OAuth2 or JWT for production use
6. **Sanitization**: Sanitize user inputs before sending to LLM

## 📈 Performance Optimization

1. **Caching**: Cache agent responses for repeated queries
2. **Async**: Use async/await for concurrent operations
3. **Connection Pooling**: Reuse LLM connections
4. **Lazy Loading**: Load agents on-demand
5. **Pagination**: Implement pagination for history endpoints
6. **Streaming**: Add streaming responses for long agent outputs

## 🎓 Best Practices

1. **Use core module** for any business logic
2. **Service layer** for orchestration and state management
3. **Keep interfaces thin** - delegate to services
4. **Type hints** everywhere for better IDE support
5. **Error handling** at every layer
6. **Logging** for debugging and monitoring
7. **Documentation** for all public APIs

## 🔄 Migration Guide

### From Old Structure to New

**Old Code:**
```python
from multi_agent_chat import Agent, GroupChat
```

**New Code:**
```python
from core import Agent, GroupChat
```

**CLI remains compatible** - just update imports internally.

**New API usage:**
- Use REST endpoints instead of direct Python calls
- Better for microservices and web frontends
- Provides clear API contract

## 📝 Summary

The refactored architecture provides:
- ✅ **Clear separation** between core logic, services, and interfaces
- ✅ **Multiple interfaces** (CLI and REST API) using same core
- ✅ **Extensibility** for new features and integrations
- ✅ **Testability** with well-defined boundaries
- ✅ **Scalability** ready for production deployment
- ✅ **Maintainability** with organized code structure

The system is now ready for:
- Frontend integration (React, Vue, etc.)
- Multiple simultaneous sessions
- Different LLM providers
- Persistent storage
- Real-time features (WebSocket)
- Production deployment
