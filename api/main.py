"""
FastAPI application for Multi-Agent Chat System.
Provides comprehensive REST API for managing chat sessions, agents, and conversations.
"""

from fastapi import FastAPI, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from api.models import (
    SessionCreate, SessionResponse,
    AgentPersonalityRequest, PresetAgentRequest, CreateAgentsRequest,
    AgentResponse, MessageRequest, MessageResponse,
    AgentResponseRequest, ConversationRoundResponse,
    ErrorResponse, SuccessResponse, PresetInfo
)
from api.services import ChatSessionManager, AgentService, ChatService
from core import PREDEFINED_PERSONALITIES, LANGUAGES, AgentPersonality

# Initialize FastAPI app
app = FastAPI(
    title="Multi-Agent Chat API",
    description="Comprehensive API for managing multi-agent chat sessions with AI agents",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
session_manager = ChatSessionManager()
agent_service = AgentService(session_manager)
chat_service = ChatService(session_manager)


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


# Root endpoints
@app.get("/")
async def root():
    """API root endpoint with available routes."""
    return {
        "name": "Multi-Agent Chat API",
        "version": "2.0.0",
        "description": "Comprehensive API for multi-agent conversations",
        "endpoints": {
            "sessions": "/sessions",
            "agents": "/sessions/{session_id}/agents",
            "chat": "/sessions/{session_id}/chat",
            "presets": "/presets",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "multi-agent-chat-api",
        "version": "2.0.0"
    }


# Session Management Endpoints
@app.post("/sessions", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(session: SessionCreate):
    """
    Create a new chat session.
    
    A session is a container for agents and their conversations.
    """
    if session.language not in LANGUAGES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported language. Available: {list(LANGUAGES.keys())}"
        )
    
    session_obj = session_manager.create_session(session.name, session.language)
    return SessionResponse(
        session_id=session_obj.session_id,
        name=session_obj.name,
        created_at=session_obj.created_at,
        active=session_obj.active,
        language=session_obj.language,
        metadata=session_obj.metadata
    )


@app.get("/sessions", response_model=List[SessionResponse])
async def list_sessions():
    """List all active chat sessions."""
    sessions = session_manager.list_sessions()
    return [
        SessionResponse(
            session_id=s.session_id,
            name=s.name,
            created_at=s.created_at,
            active=s.active,
            language=s.language,
            metadata=s.metadata
        )
        for s in sessions
    ]


@app.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """Get information about a specific session."""
    session = session_manager.get_session_metadata(session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return SessionResponse(
        session_id=session.session_id,
        name=session.name,
        created_at=session.created_at,
        active=session.active,
        language=session.language,
        metadata=session.metadata
    )


@app.delete("/sessions/{session_id}", response_model=SuccessResponse)
async def delete_session(session_id: str):
    """Delete a chat session."""
    success = session_manager.delete_session(session_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return SuccessResponse(message=f"Session '{session_id}' deleted successfully")


# Agent Management Endpoints
@app.get("/presets", response_model=List[PresetInfo])
async def list_presets():
    """List all available preset agents."""
    return [
        PresetInfo(
            preset_name=key,
            name=personality.name,
            role=personality.role,
            personality_traits=personality.personality_traits
        )
        for key, personality in PREDEFINED_PERSONALITIES.items()
    ]


@app.post("/sessions/{session_id}/agents/preset", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def add_preset_agent(session_id: str, request: PresetAgentRequest):
    """Add a preset agent to a session."""
    agent = agent_service.add_preset_agent(session_id, request.preset_name, request.model_name)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found or preset '{request.preset_name}' invalid"
        )
    
    return AgentResponse(
        name=agent.name,
        role=agent.personality.role,
        personality_traits=agent.personality.personality_traits,
        speaking_style=agent.personality.speaking_style,
        background=agent.personality.background
    )


@app.post("/sessions/{session_id}/agents/custom", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def add_custom_agent(session_id: str, request: AgentPersonalityRequest):
    """Add a custom agent with specified personality to a session."""
    personality = AgentPersonality(
        name=request.name,
        role=request.role,
        personality_traits=request.personality_traits,
        speaking_style=request.speaking_style,
        background=request.background
    )
    
    agent = agent_service.add_agent_to_session(session_id, personality)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return AgentResponse(
        name=agent.name,
        role=agent.personality.role,
        personality_traits=agent.personality.personality_traits,
        speaking_style=agent.personality.speaking_style,
        background=agent.personality.background
    )


@app.post("/sessions/{session_id}/agents/create", response_model=List[AgentResponse], status_code=status.HTTP_201_CREATED)
async def create_agents_by_theme(session_id: str, request: CreateAgentsRequest):
    """Auto-create agents based on a theme using AI."""
    agents = agent_service.create_agents_for_session(session_id, request.theme, request.count)
    if not agents:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return [
        AgentResponse(
            name=agent.name,
            role=agent.personality.role,
            personality_traits=agent.personality.personality_traits,
            speaking_style=agent.personality.speaking_style,
            background=agent.personality.background
        )
        for agent in agents
    ]


@app.get("/sessions/{session_id}/agents", response_model=List[AgentResponse])
async def list_agents(session_id: str):
    """List all agents in a session."""
    agents = agent_service.list_agents_in_session(session_id)
    if agents is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return [AgentResponse(**agent) for agent in agents]


@app.delete("/sessions/{session_id}/agents/{agent_name}", response_model=SuccessResponse)
async def remove_agent(session_id: str, agent_name: str):
    """Remove an agent from a session."""
    success = agent_service.remove_agent_from_session(session_id, agent_name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' or agent '{agent_name}' not found"
        )
    
    return SuccessResponse(message=f"Agent '{agent_name}' removed successfully")


# Chat/Conversation Endpoints
@app.post("/sessions/{session_id}/chat/message", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(session_id: str, request: MessageRequest):
    """Send a message in a session."""
    message = chat_service.send_message(
        session_id,
        request.sender,
        request.content,
        request.is_human
    )
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return MessageResponse(
        sender=message.sender,
        content=message.content,
        timestamp=message.timestamp.isoformat(),
        is_human=message.is_human
    )


@app.post("/sessions/{session_id}/chat/agent-response", response_model=MessageResponse)
async def get_agent_response(session_id: str, request: AgentResponseRequest):
    """Get a response from a specific agent."""
    response = chat_service.get_agent_response(session_id, request.agent_name)
    
    if response is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' or agent '{request.agent_name}' not found"
        )
    
    # Get the message from history
    session = session_manager.get_session(session_id)
    if session and session.conversation_history:
        last_msg = session.conversation_history[-1]
        return MessageResponse(
            sender=last_msg.sender,
            content=last_msg.content,
            timestamp=last_msg.timestamp.isoformat(),
            is_human=last_msg.is_human
        )
    
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Failed to get agent response"
    )


@app.post("/sessions/{session_id}/chat/round", response_model=List[ConversationRoundResponse])
async def conversation_round(session_id: str):
    """
    Get responses from all agents in sequence.
    
    This simulates a conversation round where each agent responds in turn.
    """
    responses = chat_service.conversation_round(session_id)
    
    if responses is None or len(responses) == 0:
        session = session_manager.get_session(session_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session '{session_id}' not found"
            )
        # Session exists but has no agents
        return []
    
    return [ConversationRoundResponse(**resp) for resp in responses]


@app.get("/sessions/{session_id}/chat/history", response_model=List[MessageResponse])
async def get_history(
    session_id: str,
    count: Optional[int] = Query(None, description="Number of recent messages to retrieve")
):
    """Get conversation history from a session."""
    history = chat_service.get_conversation_history(session_id, count)
    
    if history is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return [MessageResponse(**msg) for msg in history]


@app.delete("/sessions/{session_id}/chat/history", response_model=SuccessResponse)
async def clear_history(session_id: str):
    """Clear conversation history in a session."""
    success = chat_service.clear_history(session_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found"
        )
    
    return SuccessResponse(message="Conversation history cleared successfully")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
