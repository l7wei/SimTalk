"""
FastAPI Application for Multi-Agent Chat Service
Integrated with MongoDB for persistence
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Optional
from datetime import datetime
import asyncio
import json
import os
import sys

# Import core services
from .core import (
    AgentService, ChatService, ConversationService,
    schemas, PREDEFINED_PERSONALITIES,
)
from . import database as db

# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Chat API",
    description="Comprehensive API for managing multi-agent conversations with MongoDB persistence",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware - allow all origins for local development
# ⚠️ SECURITY WARNING: For production, restrict to specific domains:
# allow_origins=["https://yourdomain.com", "https://www.yourdomain.com"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session storage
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


@app.on_event("startup")
async def startup_event():
    """Connect to database on startup"""
    db.connect_db()


@app.on_event("shutdown")
async def shutdown_event():
    """Disconnect from database on shutdown"""
    db.disconnect_db()


def get_session_services(session_id: str):
    """Get or create services for a session"""
    if session_id not in chat_sessions:
        model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
        agent_services[session_id] = AgentService(model_name)
        chat_sessions[session_id] = ChatService(f"Session-{session_id}")
        conversation_services[session_id] = ConversationService(chat_sessions[session_id])
    
    return {
        "agent_service": agent_services[session_id],
        "chat_service": chat_sessions[session_id],
        "conversation_service": conversation_services[session_id],
    }


# ============================================================================
# Health & Root Endpoints
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    db_status = "connected" if db.get_db() is not None else "disconnected"
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "openai": "configured" if os.getenv("OPENAI_API_KEY") else "not_configured"
    }


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "Multi-Agent Chat API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health"
    }


# ============================================================================
# Room Management Endpoints
# ============================================================================

@app.post("/api/rooms")
async def create_room(name: str, description: str = ""):
    """Create a new chat room"""
    try:
        room_id = db.create_room(name, description)
        room = db.get_room(room_id)
        return room
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rooms")
async def list_rooms():
    """List all chat rooms"""
    try:
        rooms = db.list_rooms()
        return {"rooms": rooms, "total": len(rooms)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rooms/{room_id}")
async def get_room(room_id: str):
    """Get a specific room"""
    try:
        room = db.get_room(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        return room
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# User Profile Endpoints
# ============================================================================

@app.post("/api/profiles")
async def create_profile(username: str, avatar_url: str = ""):
    """Create a user profile"""
    try:
        profile_id = db.create_user_profile(username, avatar_url)
        profile = db.get_user_profile(profile_id)
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/profiles/{profile_id}")
async def get_profile(profile_id: str):
    """Get a user profile"""
    try:
        profile = db.get_user_profile(profile_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        return profile
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Agent Management Endpoints
# ============================================================================

@app.post("/api/rooms/{room_id}/agents/preset")
async def create_preset_agent(room_id: str, preset_name: str, language: str = "zh"):
    """Create a preset agent for a room"""
    try:
        services = get_session_services(room_id)
        agent_service = services["agent_service"]
        chat_service = services["chat_service"]
        
        agent = agent_service.create_preset_agent(preset_name)
        if not agent:
            raise HTTPException(status_code=400, detail=f"Unknown preset: {preset_name}")
        
        agent.set_language(language)
        chat_service.add_agent(agent)
        
        # Save to database
        agent_id = db.create_agent(
            room_id=room_id,
            name=agent.name,
            role=agent.personality.role,
            personality_traits=agent.personality.personality_traits,
            speaking_style=agent.personality.speaking_style,
            background=agent.personality.background,
            language=language
        )
        
        return {
            "id": agent_id,
            "name": agent.name,
            "role": agent.personality.role,
            "personality_traits": agent.personality.personality_traits,
            "speaking_style": agent.personality.speaking_style,
            "background": agent.personality.background,
            "language": language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rooms/{room_id}/agents/custom")
async def create_custom_agent(
    room_id: str,
    name: str,
    role: str,
    personality_traits: str,
    speaking_style: str,
    background: str = "",
    language: str = "zh"
):
    """Create a custom agent for a room"""
    try:
        services = get_session_services(room_id)
        agent_service = services["agent_service"]
        chat_service = services["chat_service"]
        
        agent = agent_service.create_custom_agent(
            name=name,
            role=role,
            personality_traits=personality_traits,
            speaking_style=speaking_style,
            background=background
        )
        agent.set_language(language)
        chat_service.add_agent(agent)
        
        # Save to database
        agent_id = db.create_agent(
            room_id=room_id,
            name=name,
            role=role,
            personality_traits=personality_traits,
            speaking_style=speaking_style,
            background=background,
            language=language
        )
        
        return {
            "id": agent_id,
            "name": name,
            "role": role,
            "personality_traits": personality_traits,
            "speaking_style": speaking_style,
            "background": background,
            "language": language
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rooms/{room_id}/agents")
async def get_room_agents(room_id: str):
    """Get all agents for a room"""
    try:
        agents = db.get_agents(room_id)
        return {"agents": agents, "total": len(agents)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/rooms/{room_id}/agents/{agent_id}")
async def delete_room_agent(room_id: str, agent_id: str):
    """Delete an agent from a room"""
    try:
        success = db.delete_agent(agent_id)
        if not success:
            raise HTTPException(status_code=404, detail="Agent not found")
        return {"message": "Agent deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/agents/presets")
async def list_presets():
    """List all available agent presets"""
    presets = {}
    for key, personality in PREDEFINED_PERSONALITIES.items():
        presets[key] = {
            "name": personality.name,
            "role": personality.role,
            "personality_traits": personality.personality_traits,
            "speaking_style": personality.speaking_style,
            "background": personality.background
        }
    return {"presets": presets}


# ============================================================================
# Message & Conversation Endpoints
# ============================================================================

@app.post("/api/rooms/{room_id}/messages")
async def create_message(room_id: str, sender: str, content: str, is_human: bool = True):
    """Add a message to a room"""
    try:
        message_id = db.create_message(room_id, sender, content, is_human)
        
        # Also add to chat service if session exists
        if room_id in chat_sessions:
            chat_sessions[room_id].add_message(sender, content, is_human)
        
        return {
            "id": message_id,
            "room_id": room_id,
            "sender": sender,
            "content": content,
            "is_human": is_human,
            "created_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/rooms/{room_id}/messages")
async def get_room_messages(room_id: str, limit: int = 50):
    """Get messages for a room"""
    try:
        messages = db.get_messages(room_id, limit)
        return {"messages": messages, "total": len(messages)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rooms/{room_id}/agents/{agent_name}/respond")
async def get_agent_response(room_id: str, agent_name: str):
    """Get a response from a specific agent"""
    try:
        services = get_session_services(room_id)
        chat_service = services["chat_service"]
        
        # Load agents from database if not in session
        if not chat_service.list_agents():
            agents = db.get_agents(room_id)
            for agent_data in agents:
                agent_service = services["agent_service"]
                agent = agent_service.create_custom_agent(
                    name=agent_data["name"],
                    role=agent_data["role"],
                    personality_traits=agent_data["personality_traits"],
                    speaking_style=agent_data["speaking_style"],
                    background=agent_data.get("background", "")
                )
                agent.set_language(agent_data.get("language", "zh"))
                chat_service.add_agent(agent)
        
        response = chat_service.get_agent_response(agent_name)
        if not response:
            raise HTTPException(status_code=500, detail="Failed to get agent response")
        
        # Save response to database
        db.create_message(room_id, agent_name, response, is_human=False)
        
        return {
            "agent_name": agent_name,
            "response": response,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# WebSocket Endpoint for Real-time Chat
# ============================================================================

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(room_id, websocket)
    services = get_session_services(room_id)
    chat_service = services["chat_service"]
    conversation_service = services["conversation_service"]
    
    # Load agents from database
    agents = db.get_agents(room_id)
    for agent_data in agents:
        agent_service = services["agent_service"]
        agent = agent_service.create_custom_agent(
            name=agent_data["name"],
            role=agent_data["role"],
            personality_traits=agent_data["personality_traits"],
            speaking_style=agent_data["speaking_style"],
            background=agent_data.get("background", "")
        )
        agent.set_language(agent_data.get("language", "zh"))
        chat_service.add_agent(agent)
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = message_data.get("type", "message")
            content = message_data.get("content", "")
            sender = message_data.get("sender", "User")
            
            if message_type == "message":
                # Save user message to database
                db.create_message(room_id, sender, content, is_human=True)
                chat_service.add_message(sender, content, is_human=True)
                
                # Echo user message
                await manager.send_message(room_id, {
                    "type": "user_message",
                    "sender": sender,
                    "content": content,
                    "timestamp": datetime.utcnow().isoformat(),
                    "is_human": True
                })
                
                # Get agent responses
                mentioned_agents = message_data.get("mentioned_agents", [])
                if mentioned_agents:
                    responses = conversation_service.get_responses_for_mentioned_agents(set(mentioned_agents))
                else:
                    responses = conversation_service.auto_conversation_round(rounds=2, username=sender)
                
                # Send agent responses
                for agent_name, response in responses:
                    # Save to database
                    db.create_message(room_id, agent_name, response, is_human=False)
                    
                    await manager.send_message(room_id, {
                        "type": "agent_response",
                        "sender": agent_name,
                        "content": response,
                        "timestamp": datetime.utcnow().isoformat(),
                        "is_human": False
                    })
                    await asyncio.sleep(0.5)
                    
    except WebSocketDisconnect:
        manager.disconnect(room_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(room_id)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
