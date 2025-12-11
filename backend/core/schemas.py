"""
Pydantic Schemas for API data validation
Request/Response models for the FastAPI interface
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# Agent Schemas
class AgentPersonalitySchema(BaseModel):
    """Schema for agent personality."""
    name: str = Field(..., description="Agent's name")
    role: str = Field(..., description="Agent's role or profession")
    personality_traits: str = Field(..., description="Comma-separated personality traits")
    speaking_style: str = Field(..., description="How the agent speaks")
    background: str = Field(default="", description="Agent's background information")


class AgentCreateRequest(BaseModel):
    """Request to create a custom agent."""
    name: str
    role: str
    personality_traits: str
    speaking_style: str
    background: Optional[str] = ""
    language: Optional[str] = "zh"


class AgentPresetRequest(BaseModel):
    """Request to create an agent from preset."""
    preset_name: str = Field(..., description="Name of the preset (davinci, michelangelo, engineer, designer, product_manager)")
    language: Optional[str] = "zh"


class AgentThemeRequest(BaseModel):
    """Request to auto-create agents from theme."""
    theme: str = Field(..., description="Theme for agent creation (e.g., 'Greek philosophers')")
    count: int = Field(default=2, ge=1, le=10, description="Number of agents to create")
    language: Optional[str] = "zh"


class AgentResponse(BaseModel):
    """Response containing agent information."""
    name: str
    role: str
    personality_traits: str
    speaking_style: str
    background: str
    language: str


class AgentListResponse(BaseModel):
    """Response containing list of agents."""
    agents: List[AgentResponse]
    total: int


# Chat Message Schemas
class MessageCreateRequest(BaseModel):
    """Request to add a message to the conversation."""
    sender: str
    content: str
    is_human: bool = True


class MessageResponse(BaseModel):
    """Response containing message information."""
    sender: str
    content: str
    timestamp: datetime
    is_human: bool


class MessageListResponse(BaseModel):
    """Response containing list of messages."""
    messages: List[MessageResponse]
    total: int


# Chat Session Schemas
class ChatSessionCreate(BaseModel):
    """Request to create a chat session."""
    name: str = Field(default="Multi-Agent Chat", description="Name of the chat session")
    language: Optional[str] = "zh"


class ChatSessionResponse(BaseModel):
    """Response containing chat session information."""
    name: str
    agent_count: int
    message_count: int
    language: str


# Agent Response Schemas
class AgentResponseRequest(BaseModel):
    """Request to get response from an agent."""
    agent_name: str
    context_count: Optional[int] = Field(default=10, description="Number of previous messages to include as context")


class AgentResponseResponse(BaseModel):
    """Response from an agent."""
    agent_name: str
    response: str
    timestamp: datetime


# Conversation Schemas
class ConversationRoundRequest(BaseModel):
    """Request to run a conversation round."""
    mentioned_agents: Optional[List[str]] = Field(default=None, description="List of agents to respond first")
    rounds: Optional[int] = Field(default=1, ge=1, le=10, description="Number of conversation rounds")


class ConversationRoundResponse(BaseModel):
    """Response from a conversation round."""
    responses: List[AgentResponseResponse]


class AutoConversationRequest(BaseModel):
    """Request to run auto conversation mode."""
    rounds: int = Field(default=3, ge=1, le=10, description="Number of conversation rounds")
    mentioned_agents: Optional[List[str]] = None
    username: str = Field(default="User", description="Name of the user for mentions")


# Language Schemas
class LanguageSetRequest(BaseModel):
    """Request to set language."""
    language: str = Field(..., description="Language code (en, zh, ja, es, fr)")


class LanguageResponse(BaseModel):
    """Response for language operations."""
    language: str
    message: str


# Generic Response Schemas
class SuccessResponse(BaseModel):
    """Generic success response."""
    success: bool = True
    message: str
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Generic error response."""
    success: bool = False
    error: str
    detail: Optional[str] = None


# Preset Information
class PresetInfoResponse(BaseModel):
    """Information about available presets."""
    presets: Dict[str, AgentPersonalitySchema]


# Health Check
class HealthCheckResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    services: Dict[str, str]


# WebSocket Message Schemas
class WSMessageRequest(BaseModel):
    """WebSocket message from client."""
    type: str = Field(..., description="Message type: 'message', 'command', 'mention'")
    content: str
    sender: Optional[str] = "User"
    mentioned_agents: Optional[List[str]] = None


class WSMessageResponse(BaseModel):
    """WebSocket message to client."""
    type: str = Field(..., description="Message type: 'agent_response', 'user_message', 'system', 'error'")
    sender: str
    content: str
    timestamp: datetime
    is_human: bool
