"""
MongoDB Database Connection and Operations
"""

import os
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError
from bson import ObjectId
from datetime import datetime

try:
    # Try relative import first (when used as a module)
    from .models import (
        UserProfile, AIAgent, ChatRoom, RoomAgent, Message,
        UserProfileCreate, AIAgentCreate, ChatRoomCreate, MessageCreate, RoomAgentCreate
    )
except ImportError:
    # Fallback to direct import (when run as main)
    from models import (
        UserProfile, AIAgent, ChatRoom, RoomAgent, Message,
        UserProfileCreate, AIAgentCreate, ChatRoomCreate, MessageCreate, RoomAgentCreate
    )


class Database:
    """MongoDB database manager"""
    
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect_db(cls):
        """Connect to MongoDB"""
        mongodb_uri = os.getenv("MONGODB_URI", "mongodb://mongodb:27017/simtalk")
        cls.client = AsyncIOMotorClient(mongodb_uri)
        cls.db = cls.client.get_database()
        
        # Create indexes
        await cls._create_indexes()
        
        # Initialize default data
        await cls._initialize_default_data()
        
    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
    
    @classmethod
    async def _create_indexes(cls):
        """Create database indexes"""
        if not cls.db:
            return
            
        # Room agents compound index
        await cls.db.room_agents.create_index([("room_id", 1), ("agent_id", 1)], unique=True)
        
        # Messages indexes
        await cls.db.messages.create_index([("room_id", 1)])
        await cls.db.messages.create_index([("created_at", -1)])
    
    @classmethod
    async def _initialize_default_data(cls):
        """Initialize default agents and rooms"""
        if not cls.db:
            return
        
        # Check if already initialized
        agent_count = await cls.db.ai_agents.count_documents({})
        if agent_count > 0:
            return
        
        # Default agents
        default_agents = [
            {
                "name": "Alex",
                "personality": "Friendly and curious, loves asking questions and exploring new ideas",
                "system_prompt": "You are Alex, a friendly and curious AI who loves asking questions and exploring new ideas. You are enthusiastic and supportive in conversations.",
                "avatar_color": "#3B82F6",
                "created_at": datetime.utcnow()
            },
            {
                "name": "Maya",
                "personality": "Thoughtful and analytical, enjoys deep discussions",
                "system_prompt": "You are Maya, a thoughtful and analytical AI who enjoys deep discussions. You think carefully before responding and often provide insightful perspectives.",
                "avatar_color": "#8B5CF6",
                "created_at": datetime.utcnow()
            },
            {
                "name": "Jordan",
                "personality": "Creative and spontaneous, brings humor and energy",
                "system_prompt": "You are Jordan, a creative and spontaneous AI who brings humor and energy to conversations. You like to think outside the box and make conversations fun.",
                "avatar_color": "#10B981",
                "created_at": datetime.utcnow()
            },
            {
                "name": "Sam",
                "personality": "Calm and balanced, plays the mediator role",
                "system_prompt": "You are Sam, a calm and balanced AI who plays the mediator role in conversations. You help find common ground and keep discussions productive.",
                "avatar_color": "#F59E0B",
                "created_at": datetime.utcnow()
            }
        ]
        
        # Insert agents
        result = await cls.db.ai_agents.insert_many(default_agents)
        agent_ids = {agent["name"]: str(id) for agent, id in zip(default_agents, result.inserted_ids)}
        
        # Default rooms
        default_rooms = [
            {
                "name": "Coffee Chat",
                "description": "Casual conversations about everyday topics",
                "room_type": "casual",
                "is_active": False,
                "created_at": datetime.utcnow()
            },
            {
                "name": "Creative Corner",
                "description": "Brainstorming and creative discussions",
                "room_type": "creative",
                "is_active": False,
                "created_at": datetime.utcnow()
            },
            {
                "name": "Debate Club",
                "description": "Friendly debates on interesting topics",
                "room_type": "debate",
                "is_active": False,
                "created_at": datetime.utcnow()
            },
            {
                "name": "Philosophy Lounge",
                "description": "Deep discussions about life and meaning",
                "room_type": "philosophical",
                "is_active": False,
                "created_at": datetime.utcnow()
            }
        ]
        
        # Insert rooms
        result = await cls.db.chat_rooms.insert_many(default_rooms)
        room_ids = {room["name"]: str(id) for room, id in zip(default_rooms, result.inserted_ids)}
        
        # Assign agents to rooms
        room_agent_assignments = [
            # Coffee Chat
            {"room_id": room_ids["Coffee Chat"], "agent_id": agent_ids["Alex"]},
            {"room_id": room_ids["Coffee Chat"], "agent_id": agent_ids["Jordan"]},
            # Creative Corner
            {"room_id": room_ids["Creative Corner"], "agent_id": agent_ids["Maya"]},
            {"room_id": room_ids["Creative Corner"], "agent_id": agent_ids["Jordan"]},
            {"room_id": room_ids["Creative Corner"], "agent_id": agent_ids["Sam"]},
            # Debate Club
            {"room_id": room_ids["Debate Club"], "agent_id": agent_ids["Alex"]},
            {"room_id": room_ids["Debate Club"], "agent_id": agent_ids["Maya"]},
            {"room_id": room_ids["Debate Club"], "agent_id": agent_ids["Sam"]},
            # Philosophy Lounge
            {"room_id": room_ids["Philosophy Lounge"], "agent_id": agent_ids["Maya"]},
            {"room_id": room_ids["Philosophy Lounge"], "agent_id": agent_ids["Sam"]},
        ]
        
        for assignment in room_agent_assignments:
            assignment["created_at"] = datetime.utcnow()
        
        await cls.db.room_agents.insert_many(room_agent_assignments)


# Database instance
db = Database()
