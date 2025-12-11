"""
FastAPI Application for Multi-Agent Chat Service
Comprehensive API interface with WebSocket support
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
import json
import os
import sys

# Add parent directory to path only if running directly
if __name__ == "__main__":
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if parent_dir not in sys.path:
        sys.path.insert(0, parent_dir)

from core import (
    AgentService, ChatService, ConversationService,
    schemas, PREDEFINED_PERSONALITIES,
)

# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Chat API",
    description="Comprehensive API for managing multi-agent conversations",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global session storage (in production, use Redis or database)
# Session ID -> ChatService mapping
chat_sessions: Dict[str, ChatService] = {}
agent_services: Dict[str, AgentService] = {}
conversation_services: Dict[str, ConversationService] = {}

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]

    async def send_message(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(message)

manager = ConnectionManager()


# Dependency to get or create session services
def get_session_services(session_id: str = "default"):
    """Get or create services for a session."""
    if session_id not in chat_sessions:
        model_name = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
        agent_services[session_id] = AgentService(model_name)
        chat_sessions[session_id] = ChatService(f"Session-{session_id}")
        conversation_services[session_id] = ConversationService(chat_sessions[session_id])
    
    return {
        "agent_service": agent_services[session_id],
        "chat_service": chat_sessions[session_id],
        "conversation_service": conversation_services[session_id],
    }


# Health check endpoint
@app.get("/health", response_model=schemas.HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    return schemas.HealthCheckResponse(
        status="healthy",
        timestamp=datetime.now(),
        services={
            "api": "running",
            "openai": "configured" if os.getenv("OPENAI_API_KEY") else "not_configured"
        }
    )


# Root endpoint
@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "name": "Multi-Agent Chat API",
        "version": "2.0.0",
        "description": "Comprehensive API for managing multi-agent conversations",
        "docs": "/docs",
        "health": "/health"
    }


# ============================================================================
# Session Management Endpoints
# ============================================================================

@app.post("/sessions", response_model=schemas.ChatSessionResponse)
async def create_session(request: schemas.ChatSessionCreate, session_id: str = "default"):
    """Create a new chat session."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    # Set language if provided
    if request.language:
        chat_service.set_agents_language(request.language)
    
    return schemas.ChatSessionResponse(
        name=chat_service.chat.name,
        agent_count=len(chat_service.list_agents()),
        message_count=len(chat_service.get_all_messages()),
        language=request.language or "zh"
    )


@app.get("/sessions/{session_id}", response_model=schemas.ChatSessionResponse)
async def get_session(session_id: str):
    """Get session information."""
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")
    
    chat_service = chat_sessions[session_id]
    agents = chat_service.list_agents()
    language = "zh"  # Default language
    if agents:
        language = next(iter(agents.values())).language
    
    return schemas.ChatSessionResponse(
        name=chat_service.chat.name,
        agent_count=len(agents),
        message_count=len(chat_service.get_all_messages()),
        language=language
    )


@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session."""
    if session_id in chat_sessions:
        del chat_sessions[session_id]
        del agent_services[session_id]
        del conversation_services[session_id]
        return schemas.SuccessResponse(message=f"Session '{session_id}' deleted successfully")
    raise HTTPException(status_code=404, detail=f"Session '{session_id}' not found")


# ============================================================================
# Agent Management Endpoints
# ============================================================================

@app.post("/agents/preset", response_model=schemas.AgentResponse)
async def create_preset_agent(request: schemas.AgentPresetRequest, session_id: str = "default"):
    """Create an agent from a predefined preset."""
    services = get_session_services(session_id)
    agent_service = services["agent_service"]
    chat_service = services["chat_service"]
    
    agent = agent_service.create_preset_agent(request.preset_name)
    if not agent:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown preset '{request.preset_name}'. Available: {', '.join(PREDEFINED_PERSONALITIES.keys())}"
        )
    
    agent.set_language(request.language or "zh")
    chat_service.add_agent(agent)
    
    return schemas.AgentResponse(
        name=agent.name,
        role=agent.personality.role,
        personality_traits=agent.personality.personality_traits,
        speaking_style=agent.personality.speaking_style,
        background=agent.personality.background,
        language=agent.language
    )


@app.post("/agents/custom", response_model=schemas.AgentResponse)
async def create_custom_agent(request: schemas.AgentCreateRequest, session_id: str = "default"):
    """Create a custom agent."""
    services = get_session_services(session_id)
    agent_service = services["agent_service"]
    chat_service = services["chat_service"]
    
    agent = agent_service.create_custom_agent(
        name=request.name,
        role=request.role,
        personality_traits=request.personality_traits,
        speaking_style=request.speaking_style,
        background=request.background or ""
    )
    agent.set_language(request.language or "zh")
    chat_service.add_agent(agent)
    
    return schemas.AgentResponse(
        name=agent.name,
        role=agent.personality.role,
        personality_traits=agent.personality.personality_traits,
        speaking_style=agent.personality.speaking_style,
        background=agent.personality.background,
        language=agent.language
    )


@app.post("/agents/theme", response_model=schemas.AgentListResponse)
async def create_agents_from_theme(request: schemas.AgentThemeRequest, session_id: str = "default"):
    """Auto-create agents based on a theme."""
    services = get_session_services(session_id)
    agent_service = services["agent_service"]
    chat_service = services["chat_service"]
    
    try:
        agents = agent_service.create_agents_from_theme(
            theme=request.theme,
            count=request.count,
            language=request.language or "zh"
        )
        
        agent_responses = []
        for agent in agents:
            agent.set_language(request.language or "zh")
            chat_service.add_agent(agent)
            agent_responses.append(schemas.AgentResponse(
                name=agent.name,
                role=agent.personality.role,
                personality_traits=agent.personality.personality_traits,
                speaking_style=agent.personality.speaking_style,
                background=agent.personality.background,
                language=agent.language
            ))
        
        return schemas.AgentListResponse(
            agents=agent_responses,
            total=len(agent_responses)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating agents: {str(e)}")


@app.get("/agents", response_model=schemas.AgentListResponse)
async def list_agents(session_id: str = "default"):
    """List all agents in the session."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    agents = chat_service.list_agents()
    agent_responses = [
        schemas.AgentResponse(
            name=agent.name,
            role=agent.personality.role,
            personality_traits=agent.personality.personality_traits,
            speaking_style=agent.personality.speaking_style,
            background=agent.personality.background,
            language=agent.language
        )
        for agent in agents.values()
    ]
    
    return schemas.AgentListResponse(
        agents=agent_responses,
        total=len(agent_responses)
    )


@app.get("/agents/{agent_name}", response_model=schemas.AgentResponse)
async def get_agent(agent_name: str, session_id: str = "default"):
    """Get information about a specific agent."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    agent = chat_service.get_agent(agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")
    
    return schemas.AgentResponse(
        name=agent.name,
        role=agent.personality.role,
        personality_traits=agent.personality.personality_traits,
        speaking_style=agent.personality.speaking_style,
        background=agent.personality.background,
        language=agent.language
    )


@app.delete("/agents/{agent_name}")
async def remove_agent(agent_name: str, session_id: str = "default"):
    """Remove an agent from the session."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    if chat_service.remove_agent(agent_name):
        return schemas.SuccessResponse(message=f"Agent '{agent_name}' removed successfully")
    raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")


@app.get("/agents/presets/list", response_model=schemas.PresetInfoResponse)
async def list_presets():
    """List all available agent presets."""
    presets = {}
    for key, personality in PREDEFINED_PERSONALITIES.items():
        presets[key] = schemas.AgentPersonalitySchema(
            name=personality.name,
            role=personality.role,
            personality_traits=personality.personality_traits,
            speaking_style=personality.speaking_style,
            background=personality.background
        )
    
    return schemas.PresetInfoResponse(presets=presets)


# ============================================================================
# Message & Conversation Endpoints
# ============================================================================

@app.post("/messages", response_model=schemas.MessageResponse)
async def add_message(request: schemas.MessageCreateRequest, session_id: str = "default"):
    """Add a message to the conversation."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    message = chat_service.add_message(
        sender=request.sender,
        content=request.content,
        is_human=request.is_human
    )
    
    return schemas.MessageResponse(
        sender=message.sender,
        content=message.content,
        timestamp=message.timestamp,
        is_human=message.is_human
    )


@app.get("/messages", response_model=schemas.MessageListResponse)
async def get_messages(session_id: str = "default", limit: int = 10):
    """Get recent messages from the conversation."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    messages = chat_service.get_recent_messages(limit)
    message_responses = [
        schemas.MessageResponse(
            sender=msg.sender,
            content=msg.content,
            timestamp=msg.timestamp,
            is_human=msg.is_human
        )
        for msg in messages
    ]
    
    return schemas.MessageListResponse(
        messages=message_responses,
        total=len(message_responses)
    )


@app.delete("/messages")
async def clear_messages(session_id: str = "default"):
    """Clear conversation history."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    chat_service.clear_history()
    return schemas.SuccessResponse(message="Conversation history cleared successfully")


@app.post("/agents/{agent_name}/respond", response_model=schemas.AgentResponseResponse)
async def get_agent_response(agent_name: str, session_id: str = "default"):
    """Get a response from a specific agent."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    agent = chat_service.get_agent(agent_name)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent '{agent_name}' not found")
    
    try:
        response = chat_service.get_agent_response(agent_name)
        if not response:
            raise HTTPException(status_code=500, detail="Failed to get agent response")
        
        return schemas.AgentResponseResponse(
            agent_name=agent_name,
            response=response,
            timestamp=datetime.now()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting response: {str(e)}")


@app.post("/conversation/round", response_model=schemas.ConversationRoundResponse)
async def conversation_round(request: schemas.ConversationRoundRequest, session_id: str = "default"):
    """Run a conversation round with all or specified agents."""
    services = get_session_services(session_id)
    conversation_service = services["conversation_service"]
    
    try:
        if request.mentioned_agents:
            # Get responses from mentioned agents
            responses = conversation_service.get_responses_for_mentioned_agents(
                set(request.mentioned_agents)
            )
        else:
            # Run full conversation round
            responses = conversation_service.conversation_round()
        
        response_list = [
            schemas.AgentResponseResponse(
                agent_name=agent_name,
                response=response,
                timestamp=datetime.now()
            )
            for agent_name, response in responses
        ]
        
        return schemas.ConversationRoundResponse(responses=response_list)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in conversation round: {str(e)}")


@app.post("/conversation/auto", response_model=schemas.ConversationRoundResponse)
async def auto_conversation(request: schemas.AutoConversationRequest, session_id: str = "default"):
    """Run automatic conversation mode."""
    services = get_session_services(session_id)
    conversation_service = services["conversation_service"]
    
    try:
        mentioned = set(request.mentioned_agents) if request.mentioned_agents else None
        responses = conversation_service.auto_conversation_round(
            rounds=request.rounds,
            mentioned_agents=mentioned,
            username=request.username
        )
        
        response_list = [
            schemas.AgentResponseResponse(
                agent_name=agent_name,
                response=response,
                timestamp=datetime.now()
            )
            for agent_name, response in responses
        ]
        
        return schemas.ConversationRoundResponse(responses=response_list)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in auto conversation: {str(e)}")


# ============================================================================
# Language Management Endpoints
# ============================================================================

@app.post("/language", response_model=schemas.LanguageResponse)
async def set_language(request: schemas.LanguageSetRequest, session_id: str = "default"):
    """Set the language for all agents in the session."""
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    
    supported_languages = ['en', 'zh', 'ja', 'es', 'fr']
    if request.language not in supported_languages:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported language '{request.language}'. Supported: {', '.join(supported_languages)}"
        )
    
    chat_service.set_agents_language(request.language)
    return schemas.LanguageResponse(
        language=request.language,
        message=f"Language set to {request.language} for all agents"
    )


# ============================================================================
# WebSocket Endpoint for Real-time Chat
# ============================================================================

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat."""
    await manager.connect(session_id, websocket)
    services = get_session_services(session_id)
    chat_service = services["chat_service"]
    conversation_service = services["conversation_service"]
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = message_data.get("type", "message")
            content = message_data.get("content", "")
            sender = message_data.get("sender", "User")
            
            if message_type == "message":
                # Add user message
                chat_service.add_message(sender, content, is_human=True)
                
                # Send user message back to client
                await manager.send_message(session_id, {
                    "type": "user_message",
                    "sender": sender,
                    "content": content,
                    "timestamp": datetime.now().isoformat(),
                    "is_human": True
                })
                
                # Get agent responses
                mentioned_agents = message_data.get("mentioned_agents", [])
                if mentioned_agents:
                    responses = conversation_service.get_responses_for_mentioned_agents(
                        set(mentioned_agents)
                    )
                else:
                    # Auto conversation mode
                    responses = conversation_service.auto_conversation_round(
                        rounds=3,
                        username=sender
                    )
                
                # Send agent responses to client
                for agent_name, response in responses:
                    await manager.send_message(session_id, {
                        "type": "agent_response",
                        "sender": agent_name,
                        "content": response,
                        "timestamp": datetime.now().isoformat(),
                        "is_human": False
                    })
                    await asyncio.sleep(0.5)  # Small delay for readability
                    
            elif message_type == "command":
                # Handle commands (e.g., /agents, /clear)
                if content == "/agents":
                    agents = chat_service.list_agents()
                    agent_list = [{"name": a.name, "role": a.personality.role} for a in agents.values()]
                    await manager.send_message(session_id, {
                        "type": "system",
                        "content": f"Active agents: {json.dumps(agent_list)}",
                        "timestamp": datetime.now().isoformat()
                    })
                elif content == "/clear":
                    chat_service.clear_history()
                    await manager.send_message(session_id, {
                        "type": "system",
                        "content": "Conversation history cleared",
                        "timestamp": datetime.now().isoformat()
                    })
                    
    except WebSocketDisconnect:
        manager.disconnect(session_id)
    except Exception as e:
        await manager.send_message(session_id, {
            "type": "error",
            "content": f"Error: {str(e)}",
            "timestamp": datetime.now().isoformat()
        })
        manager.disconnect(session_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
