"""
Unified Backend API for SimTalk
Integrates multi-agent chat with frontend requirements
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Optional
from datetime import datetime
from bson import ObjectId
import asyncio
import json
import os
import sys

# Add parent directory to path
parent_dir = os.path.dirname(os.path.abspath(__file__))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from core import (
    Agent, AgentPersonality, AgentService as CoreAgentService,
    ChatService as CoreChatService, ConversationService,
    PREDEFINED_PERSONALITIES
)

from database import db
from models import (
    UserProfile, AIAgent, ChatRoom, RoomAgent, Message,
    UserProfileCreate, AIAgentCreate, ChatRoomCreate, MessageCreate, RoomAgentCreate
)

# Create FastAPI app
app = FastAPI(
    title="SimTalk API",
    description="Unified API for multi-agent conversations with persistence",
    version="3.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Startup and shutdown events
@app.on_event("startup")
async def startup_db():
    """Connect to database on startup"""
    await db.connect_db()


@app.on_event("shutdown")
async def shutdown_db():
    """Close database connection on shutdown"""
    await db.close_db()


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.room_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, room_id: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.room_connections:
            self.room_connections[room_id] = []
        self.room_connections[room_id].append(websocket)

    def disconnect(self, room_id: str, websocket: WebSocket):
        if room_id in self.room_connections:
            self.room_connections[room_id].remove(websocket)

    async def broadcast(self, room_id: str, message: dict):
        """Broadcast message to all connections in a room"""
        if room_id in self.room_connections:
            disconnected = []
            for connection in self.room_connections[room_id]:
                try:
                    await connection.send_json(message)
                except:
                    disconnected.append(connection)
            
            # Remove disconnected clients
            for connection in disconnected:
                self.room_connections[room_id].remove(connection)


manager = ConnectionManager()


# Active conversation sessions for rooms
active_sessions: Dict[str, Dict] = {}


def get_or_create_session(room_id: str):
    """Get or create a conversation session for a room"""
    if room_id not in active_sessions:
        model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
        active_sessions[room_id] = {
            "agent_service": CoreAgentService(model_name),
            "chat_service": CoreChatService(f"Room-{room_id}"),
            "agents_loaded": False
        }
    return active_sessions[room_id]


# ============================================================================
# Health Check
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "database": "connected" if db.db else "disconnected",
        "openai": "configured" if os.getenv("OPENAI_API_KEY") else "not_configured"
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "SimTalk API",
        "version": "3.0.0",
        "docs": "/docs"
    }


# ============================================================================
# User Profile Endpoints
# ============================================================================

@app.post("/api/user-profiles", response_model=UserProfile)
async def create_user_profile(profile: UserProfileCreate):
    """Create a new user profile"""
    profile_dict = profile.dict()
    profile_dict["created_at"] = datetime.utcnow()
    profile_dict["updated_at"] = datetime.utcnow()
    
    result = await db.db.user_profiles.insert_one(profile_dict)
    profile_dict["_id"] = result.inserted_id
    
    return UserProfile(**profile_dict)


@app.get("/api/user-profiles/{profile_id}", response_model=UserProfile)
async def get_user_profile(profile_id: str):
    """Get a user profile by ID"""
    if not ObjectId.is_valid(profile_id):
        raise HTTPException(status_code=400, detail="Invalid profile ID")
    
    profile = await db.db.user_profiles.find_one({"_id": ObjectId(profile_id)})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return UserProfile(**profile)


@app.put("/api/user-profiles/{profile_id}", response_model=UserProfile)
async def update_user_profile(profile_id: str, profile: UserProfileCreate):
    """Update a user profile"""
    if not ObjectId.is_valid(profile_id):
        raise HTTPException(status_code=400, detail="Invalid profile ID")
    
    profile_dict = profile.dict()
    profile_dict["updated_at"] = datetime.utcnow()
    
    result = await db.db.user_profiles.update_one(
        {"_id": ObjectId(profile_id)},
        {"$set": profile_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    updated_profile = await db.db.user_profiles.find_one({"_id": ObjectId(profile_id)})
    return UserProfile(**updated_profile)


# ============================================================================
# Chat Room Endpoints
# ============================================================================

@app.get("/api/chat-rooms", response_model=List[ChatRoom])
async def list_chat_rooms():
    """List all chat rooms"""
    rooms = await db.db.chat_rooms.find().to_list(100)
    return [ChatRoom(**room) for room in rooms]


@app.get("/api/chat-rooms/{room_id}")
async def get_chat_room(room_id: str):
    """Get a chat room by ID"""
    if not ObjectId.is_valid(room_id):
        raise HTTPException(status_code=400, detail="Invalid room ID")
    
    room = await db.db.chat_rooms.find_one({"_id": ObjectId(room_id)})
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    
    # Get agents in this room
    room_agents = await db.db.room_agents.find({"room_id": room_id}).to_list(100)
    agent_ids = [ObjectId(ra["agent_id"]) for ra in room_agents]
    
    agents = []
    if agent_ids:
        agents = await db.db.ai_agents.find({"_id": {"$in": agent_ids}}).to_list(100)
    
    return {
        **ChatRoom(**room).dict(),
        "agents": [AIAgent(**agent).dict() for agent in agents]
    }


@app.post("/api/chat-rooms", response_model=ChatRoom)
async def create_chat_room(room: ChatRoomCreate):
    """Create a new chat room"""
    room_dict = room.dict()
    room_dict["created_at"] = datetime.utcnow()
    room_dict["is_active"] = False
    
    result = await db.db.chat_rooms.insert_one(room_dict)
    room_dict["_id"] = result.inserted_id
    
    return ChatRoom(**room_dict)


@app.put("/api/chat-rooms/{room_id}/active")
async def toggle_room_active(room_id: str, is_active: bool):
    """Toggle room active status"""
    if not ObjectId.is_valid(room_id):
        raise HTTPException(status_code=400, detail="Invalid room ID")
    
    result = await db.db.chat_rooms.update_one(
        {"_id": ObjectId(room_id)},
        {"$set": {"is_active": is_active}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Room not found")
    
    return {"success": True, "is_active": is_active}


# ============================================================================
# AI Agent Endpoints
# ============================================================================

@app.get("/api/ai-agents", response_model=List[AIAgent])
async def list_ai_agents():
    """List all AI agents"""
    agents = await db.db.ai_agents.find().to_list(100)
    return [AIAgent(**agent) for agent in agents]


@app.get("/api/ai-agents/{agent_id}", response_model=AIAgent)
async def get_ai_agent(agent_id: str):
    """Get an AI agent by ID"""
    if not ObjectId.is_valid(agent_id):
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    
    agent = await db.db.ai_agents.find_one({"_id": ObjectId(agent_id)})
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return AIAgent(**agent)


@app.post("/api/ai-agents", response_model=AIAgent)
async def create_ai_agent(agent: AIAgentCreate):
    """Create a new AI agent"""
    agent_dict = agent.dict()
    agent_dict["created_at"] = datetime.utcnow()
    
    result = await db.db.ai_agents.insert_one(agent_dict)
    agent_dict["_id"] = result.inserted_id
    
    return AIAgent(**agent_dict)


# ============================================================================
# Room-Agent Association Endpoints
# ============================================================================

@app.post("/api/room-agents")
async def add_agent_to_room(room_agent: RoomAgentCreate):
    """Add an agent to a room"""
    # Verify room and agent exist
    if not ObjectId.is_valid(room_agent.room_id) or not ObjectId.is_valid(room_agent.agent_id):
        raise HTTPException(status_code=400, detail="Invalid room or agent ID")
    
    room = await db.db.chat_rooms.find_one({"_id": ObjectId(room_agent.room_id)})
    agent = await db.db.ai_agents.find_one({"_id": ObjectId(room_agent.agent_id)})
    
    if not room or not agent:
        raise HTTPException(status_code=404, detail="Room or agent not found")
    
    # Add to room_agents
    room_agent_dict = room_agent.dict()
    room_agent_dict["created_at"] = datetime.utcnow()
    
    try:
        await db.db.room_agents.insert_one(room_agent_dict)
    except Exception as e:
        if "duplicate" in str(e).lower():
            raise HTTPException(status_code=400, detail="Agent already in room")
        raise
    
    return {"success": True, "message": "Agent added to room"}


@app.get("/api/rooms/{room_id}/agents")
async def get_room_agents(room_id: str):
    """Get all agents in a room"""
    if not ObjectId.is_valid(room_id):
        raise HTTPException(status_code=400, detail="Invalid room ID")
    
    room_agents = await db.db.room_agents.find({"room_id": room_id}).to_list(100)
    agent_ids = [ObjectId(ra["agent_id"]) for ra in room_agents]
    
    agents = []
    if agent_ids:
        agents = await db.db.ai_agents.find({"_id": {"$in": agent_ids}}).to_list(100)
    
    return [AIAgent(**agent).dict() for agent in agents]


# ============================================================================
# Message Endpoints
# ============================================================================

@app.get("/api/rooms/{room_id}/messages")
async def get_room_messages(room_id: str, limit: int = Query(50, ge=1, le=100)):
    """Get messages from a room"""
    if not ObjectId.is_valid(room_id):
        raise HTTPException(status_code=400, detail="Invalid room ID")
    
    messages = await db.db.messages.find({"room_id": room_id}).sort("created_at", -1).limit(limit).to_list(limit)
    messages.reverse()  # Show oldest first
    
    # Enrich messages with agent/user data
    enriched_messages = []
    for msg in messages:
        msg_dict = Message(**msg).dict()
        
        # Get agent data if agent message
        if msg.get("agent_id"):
            agent = await db.db.ai_agents.find_one({"_id": ObjectId(msg["agent_id"])})
            if agent:
                msg_dict["agent"] = AIAgent(**agent).dict()
        
        # Get user profile if user message
        if msg.get("user_profile_id"):
            profile = await db.db.user_profiles.find_one({"_id": ObjectId(msg["user_profile_id"])})
            if profile:
                msg_dict["user_profile"] = UserProfile(**profile).dict()
        
        enriched_messages.append(msg_dict)
    
    return enriched_messages


@app.post("/api/messages")
async def create_message(message: MessageCreate):
    """Create a new message"""
    if not ObjectId.is_valid(message.room_id):
        raise HTTPException(status_code=400, detail="Invalid room ID")
    
    message_dict = message.dict()
    message_dict["created_at"] = datetime.utcnow()
    
    result = await db.db.messages.insert_one(message_dict)
    message_dict["_id"] = result.inserted_id
    
    # Broadcast to WebSocket connections
    await manager.broadcast(message.room_id, {
        "type": "new_message",
        "message": Message(**message_dict).dict()
    })
    
    return Message(**message_dict)


# ============================================================================
# WebSocket Endpoint for Real-time Chat
# ============================================================================

@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    """WebSocket endpoint for real-time chat in a room"""
    await manager.connect(room_id, websocket)
    
    # Get or create session
    session = get_or_create_session(room_id)
    agent_service = session["agent_service"]
    chat_service = session["chat_service"]
    
    # Load agents if not already loaded
    if not session["agents_loaded"]:
        try:
            # Get agents from database
            room_agents = await db.db.room_agents.find({"room_id": room_id}).to_list(100)
            agent_ids = [ObjectId(ra["agent_id"]) for ra in room_agents]
            
            if agent_ids:
                db_agents = await db.db.ai_agents.find({"_id": {"$in": agent_ids}}).to_list(100)
                
                # Create Agent instances
                for db_agent in db_agents:
                    personality = AgentPersonality(
                        name=db_agent["name"],
                        role="AI Conversational Agent",
                        personality_traits=db_agent["personality"],
                        speaking_style="Natural and engaging",
                        background=db_agent["system_prompt"]
                    )
                    
                    agent = Agent(personality, agent_service.model_name)
                    agent.system_prompt = db_agent["system_prompt"]
                    chat_service.add_agent(agent)
                
                session["agents_loaded"] = True
        except Exception as e:
            print(f"Error loading agents: {e}")
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message_type = message_data.get("type", "message")
            content = message_data.get("content", "")
            sender = message_data.get("sender", "User")
            user_profile_id = message_data.get("user_profile_id")
            
            if message_type == "message":
                # Save user message to database
                user_msg = MessageCreate(
                    room_id=room_id,
                    content=content,
                    is_user_message=True,
                    user_profile_id=user_profile_id
                )
                user_msg_dict = user_msg.dict()
                user_msg_dict["created_at"] = datetime.utcnow()
                await db.db.messages.insert_one(user_msg_dict)
                
                # Add to chat service
                chat_service.add_message(sender, content, is_human=True)
                
                # Broadcast user message
                await manager.broadcast(room_id, {
                    "type": "user_message",
                    "sender": sender,
                    "content": content,
                    "timestamp": datetime.utcnow().isoformat(),
                    "is_user_message": True
                })
                
                # Get agent responses (auto conversation)
                conversation_service = ConversationService(chat_service)
                responses = conversation_service.auto_conversation_round(rounds=2, username=sender)
                
                # Send and save agent responses
                for agent_name, response in responses:
                    # Get agent ID from database
                    db_agent = await db.db.ai_agents.find_one({"name": agent_name})
                    
                    if db_agent:
                        # Save to database
                        agent_msg = MessageCreate(
                            room_id=room_id,
                            content=response,
                            is_user_message=False,
                            agent_id=str(db_agent["_id"])
                        )
                        agent_msg_dict = agent_msg.dict()
                        agent_msg_dict["created_at"] = datetime.utcnow()
                        await db.db.messages.insert_one(agent_msg_dict)
                        
                        # Broadcast agent response
                        await manager.broadcast(room_id, {
                            "type": "agent_message",
                            "sender": agent_name,
                            "content": response,
                            "timestamp": datetime.utcnow().isoformat(),
                            "is_user_message": False,
                            "agent": AIAgent(**db_agent).dict()
                        })
                        
                        await asyncio.sleep(0.5)  # Small delay between responses
                    
    except WebSocketDisconnect:
        manager.disconnect(room_id, websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(room_id, websocket)


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("API_PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
