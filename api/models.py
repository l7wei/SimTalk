"""
API request/response models for FastAPI.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# Session Models
class SessionCreate(BaseModel):
    """Request model for creating a session."""
    name: str = Field(default="Chat Session", description="Name of the chat session")
    language: str = Field(default="zh", description="Language code (en, zh, ja, es, fr)")


class SessionResponse(BaseModel):
    """Response model for session information."""
    session_id: str
    name: str
    created_at: datetime
    active: bool
    language: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Agent Models
class AgentPersonalityRequest(BaseModel):
    """Request model for creating a custom agent."""
    name: str = Field(..., description="Name of the agent")
    role: str = Field(..., description="Role or profession of the agent")
    personality_traits: str = Field(..., description="Comma-separated personality traits")
    speaking_style: str = Field(..., description="How the agent speaks")
    background: str = Field(default="", description="Background information about the agent")


class PresetAgentRequest(BaseModel):
    """Request model for adding a preset agent."""
    preset_name: str = Field(..., description="Name of the preset (davinci, michelangelo, engineer, designer, product_manager)")
    model_name: str = Field(default="gpt-3.5-turbo", description="LLM model to use")


class CreateAgentsRequest(BaseModel):
    """Request model for auto-creating agents."""
    theme: str = Field(..., description="Theme for agent creation")
    count: int = Field(default=2, ge=1, le=10, description="Number of agents to create")


class AgentResponse(BaseModel):
    """Response model for agent information."""
    name: str
    role: str
    personality_traits: str
    speaking_style: str
    background: str


# Chat Models
class MessageRequest(BaseModel):
    """Request model for sending a message."""
    sender: str = Field(..., description="Name of the sender")
    content: str = Field(..., description="Message content")
    is_human: bool = Field(default=True, description="Whether the sender is human")


class MessageResponse(BaseModel):
    """Response model for a message."""
    sender: str
    content: str
    timestamp: str
    is_human: bool


class AgentResponseRequest(BaseModel):
    """Request model for getting agent response."""
    agent_name: str = Field(..., description="Name of the agent to respond")


class ConversationRoundResponse(BaseModel):
    """Response model for conversation round."""
    agent_name: str
    content: str
    timestamp: str


# Utility Models
class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    error_code: Optional[str] = None


class SuccessResponse(BaseModel):
    """Generic success response."""
    message: str
    data: Optional[Dict[str, Any]] = None


# Preset listing
class PresetInfo(BaseModel):
    """Information about a preset agent."""
    preset_name: str
    name: str
    role: str
    personality_traits: str
