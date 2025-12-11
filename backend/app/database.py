"""
MongoDB Database Connection and Models
"""
import os
from typing import Optional
from datetime import datetime
from pymongo import MongoClient
from pymongo.database import Database
from bson import ObjectId

# MongoDB connection
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://mongodb:27017/")
DB_NAME = "multi_agent_chat"

client: Optional[MongoClient] = None
db: Optional[Database] = None


def connect_db():
    """Connect to MongoDB"""
    global client, db
    try:
        client = MongoClient(MONGODB_URI)
        db = client[DB_NAME]
        print(f"✅ Connected to MongoDB at {MONGODB_URI}")
        
        # Create indexes
        db.chat_rooms.create_index("name")
        db.messages.create_index([("room_id", 1), ("created_at", 1)])
        db.agents.create_index([("room_id", 1), ("name", 1)])
        db.user_profiles.create_index("username")
        
        return db
    except Exception as e:
        print(f"❌ Error connecting to MongoDB: {e}")
        return None


def disconnect_db():
    """Disconnect from MongoDB"""
    global client
    if client:
        client.close()
        print("Disconnected from MongoDB")


def get_db() -> Database:
    """Get database instance"""
    global db
    if db is None:
        db = connect_db()
    return db


# Helper functions for common operations
def create_room(name: str, description: str = "") -> str:
    """Create a new chat room"""
    db = get_db()
    room = {
        "name": name,
        "description": description,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = db.chat_rooms.insert_one(room)
    return str(result.inserted_id)


def get_room(room_id: str) -> Optional[dict]:
    """Get a chat room by ID"""
    db = get_db()
    room = db.chat_rooms.find_one({"_id": ObjectId(room_id)})
    if room:
        room["id"] = str(room["_id"])
        del room["_id"]
    return room


def list_rooms() -> list:
    """List all chat rooms"""
    db = get_db()
    rooms = list(db.chat_rooms.find().sort("created_at", -1))
    for room in rooms:
        room["id"] = str(room["_id"])
        del room["_id"]
    return rooms


def create_message(room_id: str, sender: str, content: str, is_human: bool = True, agent_id: Optional[str] = None) -> str:
    """Create a new message"""
    db = get_db()
    message = {
        "room_id": room_id,
        "sender": sender,
        "content": content,
        "is_human": is_human,
        "agent_id": agent_id,
        "created_at": datetime.utcnow(),
    }
    result = db.messages.insert_one(message)
    return str(result.inserted_id)


def get_messages(room_id: str, limit: int = 50) -> list:
    """Get messages for a room"""
    db = get_db()
    messages = list(db.messages.find({"room_id": room_id}).sort("created_at", 1).limit(limit))
    for msg in messages:
        msg["id"] = str(msg["_id"])
        del msg["_id"]
    return messages


def create_agent(room_id: str, name: str, role: str, personality_traits: str, speaking_style: str, background: str = "", language: str = "zh") -> str:
    """Create a new agent"""
    db = get_db()
    agent = {
        "room_id": room_id,
        "name": name,
        "role": role,
        "personality_traits": personality_traits,
        "speaking_style": speaking_style,
        "background": background,
        "language": language,
        "created_at": datetime.utcnow(),
    }
    result = db.agents.insert_one(agent)
    return str(result.inserted_id)


def get_agents(room_id: str) -> list:
    """Get all agents for a room"""
    db = get_db()
    agents = list(db.agents.find({"room_id": room_id}))
    for agent in agents:
        agent["id"] = str(agent["_id"])
        del agent["_id"]
    return agents


def delete_agent(agent_id: str) -> bool:
    """Delete an agent"""
    db = get_db()
    result = db.agents.delete_one({"_id": ObjectId(agent_id)})
    return result.deleted_count > 0


def create_user_profile(username: str, avatar_url: str = "") -> str:
    """Create a user profile"""
    db = get_db()
    profile = {
        "username": username,
        "avatar_url": avatar_url,
        "created_at": datetime.utcnow(),
    }
    result = db.user_profiles.insert_one(profile)
    return str(result.inserted_id)


def get_user_profile(profile_id: str) -> Optional[dict]:
    """Get a user profile by ID"""
    db = get_db()
    profile = db.user_profiles.find_one({"_id": ObjectId(profile_id)})
    if profile:
        profile["id"] = str(profile["_id"])
        del profile["_id"]
    return profile
