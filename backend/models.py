"""
MongoDB Data Models for SimTalk Backend
Based on Supabase schema migrations
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")


class UserProfile(BaseModel):
    """User profile model"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    interests: List[str] = []
    occupation: str = ""
    bio: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class AIAgent(BaseModel):
    """AI Agent model"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    personality: str
    system_prompt: str
    avatar_color: str = "#3B82F6"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ChatRoom(BaseModel):
    """Chat room model"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    description: str
    room_type: str = "casual"
    is_active: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class RoomAgent(BaseModel):
    """Room-Agent junction model"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    room_id: str  # ObjectId as string
    agent_id: str  # ObjectId as string
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class Message(BaseModel):
    """Message model"""
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    room_id: str  # ObjectId as string
    agent_id: Optional[str] = None  # ObjectId as string, nullable for user messages
    user_profile_id: Optional[str] = None  # ObjectId as string, for user messages
    content: str
    is_user_message: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# Request/Response models for API
class UserProfileCreate(BaseModel):
    """Request model for creating user profile"""
    name: str
    interests: List[str] = []
    occupation: str = ""
    bio: str = ""


class AIAgentCreate(BaseModel):
    """Request model for creating AI agent"""
    name: str
    personality: str
    system_prompt: str
    avatar_color: str = "#3B82F6"


class ChatRoomCreate(BaseModel):
    """Request model for creating chat room"""
    name: str
    description: str
    room_type: str = "casual"


class MessageCreate(BaseModel):
    """Request model for creating message"""
    room_id: str
    content: str
    is_user_message: bool = False
    agent_id: Optional[str] = None
    user_profile_id: Optional[str] = None


class RoomAgentCreate(BaseModel):
    """Request model for adding agent to room"""
    room_id: str
    agent_id: str
