"""
Core module for multi-agent chat system.
This module contains shared business logic, models, and utilities.
"""

from .models import AgentPersonality, ChatMessage, ChatSession
from .agent import Agent, AgentCreator, create_agent_from_preset
from .chat import GroupChat
from .constants import (
    DEFAULT_LANGUAGE,
    LANGUAGE_INSTRUCTIONS,
    LANGUAGES,
    PREDEFINED_PERSONALITIES,
    CONVERSATION_HISTORY_LIMIT,
    RANDOM_PARTICIPATION_CHANCE,
    ASK_USER_CHANCE,
    USER_MENTION_CHANCE,
)

__all__ = [
    # Models
    "AgentPersonality",
    "ChatMessage",
    "ChatSession",
    # Agent classes
    "Agent",
    "AgentCreator",
    "create_agent_from_preset",
    # Chat management
    "GroupChat",
    # Constants
    "DEFAULT_LANGUAGE",
    "LANGUAGE_INSTRUCTIONS",
    "LANGUAGES",
    "PREDEFINED_PERSONALITIES",
    "CONVERSATION_HISTORY_LIMIT",
    "RANDOM_PARTICIPATION_CHANCE",
    "ASK_USER_CHANCE",
    "USER_MENTION_CHANCE",
]
