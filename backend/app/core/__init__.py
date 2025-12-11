"""
Core module for Multi-Agent Chat Service
Contains the business logic and models independent of CLI or API layers
"""

from .models import (
    AgentPersonality,
    Agent,
    ChatMessage,
    GroupChat,
    AgentCreator,
    PREDEFINED_PERSONALITIES,
    DEFAULT_LANGUAGE,
    LANGUAGE_INSTRUCTIONS,
)
from .services import (
    AgentService,
    ChatService,
    ConversationService,
)
from . import schemas

__all__ = [
    # Models
    "AgentPersonality",
    "Agent", 
    "ChatMessage",
    "GroupChat",
    "AgentCreator",
    "PREDEFINED_PERSONALITIES",
    "DEFAULT_LANGUAGE",
    "LANGUAGE_INSTRUCTIONS",
    # Services
    "AgentService",
    "ChatService",
    "ConversationService",
    # Schemas
    "schemas",
]
