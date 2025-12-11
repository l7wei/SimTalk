"""
Service layer for multi-agent chat system.
Provides business logic for API endpoints.
"""

from typing import List, Dict, Optional
from datetime import datetime
import uuid
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core import (
    GroupChat,
    Agent,
    AgentPersonality,
    AgentCreator,
    ChatMessage,
    ChatSession,
    create_agent_from_preset,
    PREDEFINED_PERSONALITIES,
    DEFAULT_LANGUAGE,
)


class ChatSessionManager:
    """Manages multiple chat sessions."""
    
    def __init__(self):
        self._sessions: Dict[str, GroupChat] = {}
        self._session_metadata: Dict[str, ChatSession] = {}
        
    def create_session(self, name: str = "Chat Session", language: str = DEFAULT_LANGUAGE) -> ChatSession:
        """Create a new chat session."""
        session_id = str(uuid.uuid4())
        chat = GroupChat(name=name)
        session = ChatSession(
            session_id=session_id,
            name=name,
            language=language,
        )
        
        self._sessions[session_id] = chat
        self._session_metadata[session_id] = session
        return session
        
    def get_session(self, session_id: str) -> Optional[GroupChat]:
        """Get a chat session by ID."""
        return self._sessions.get(session_id)
        
    def get_session_metadata(self, session_id: str) -> Optional[ChatSession]:
        """Get session metadata."""
        return self._session_metadata.get(session_id)
        
    def list_sessions(self) -> List[ChatSession]:
        """List all active sessions."""
        return list(self._session_metadata.values())
        
    def delete_session(self, session_id: str) -> bool:
        """Delete a chat session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            del self._session_metadata[session_id]
            return True
        return False


class AgentService:
    """Service for managing agents in chat sessions."""
    
    def __init__(self, session_manager: ChatSessionManager):
        self.session_manager = session_manager
        self._agent_creator = None  # Lazy initialization
        
    def add_agent_to_session(
        self,
        session_id: str,
        personality: AgentPersonality,
        model_name: str = "gpt-3.5-turbo"
    ) -> Optional[Agent]:
        """Add an agent to a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return None
            
        agent = Agent(personality, model_name)
        
        # Set agent language from session metadata
        metadata = self.session_manager.get_session_metadata(session_id)
        if metadata:
            agent.set_language(metadata.language)
            
        session.add_agent(agent)
        return agent
        
    def add_preset_agent(
        self,
        session_id: str,
        preset_name: str,
        model_name: str = "gpt-3.5-turbo"
    ) -> Optional[Agent]:
        """Add a preset agent to a session."""
        if preset_name.lower() not in PREDEFINED_PERSONALITIES:
            return None
            
        personality = PREDEFINED_PERSONALITIES[preset_name.lower()]
        return self.add_agent_to_session(session_id, personality, model_name)
        
    def create_agents_for_session(
        self,
        session_id: str,
        theme: str,
        count: int = 2
    ) -> List[Agent]:
        """Create and add agents based on a theme."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return []
            
        metadata = self.session_manager.get_session_metadata(session_id)
        language = metadata.language if metadata else DEFAULT_LANGUAGE
        
        # Lazy load agent creator
        if self._agent_creator is None:
            self._agent_creator = AgentCreator()
        
        agents = self._agent_creator.create_agents(theme, count, language)
        for agent in agents:
            session.add_agent(agent)
        return agents
        
    def remove_agent_from_session(self, session_id: str, agent_name: str) -> bool:
        """Remove an agent from a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return False
        return session.remove_agent(agent_name)
        
    def list_agents_in_session(self, session_id: str) -> List[Dict]:
        """List all agents in a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return []
            
        return [
            {
                "name": agent.name,
                "role": agent.personality.role,
                "personality_traits": agent.personality.personality_traits,
                "speaking_style": agent.personality.speaking_style,
                "background": agent.personality.background,
            }
            for agent in session.agents.values()
        ]


class ChatService:
    """Service for managing chat conversations."""
    
    def __init__(self, session_manager: ChatSessionManager):
        self.session_manager = session_manager
        
    def send_message(
        self,
        session_id: str,
        sender: str,
        content: str,
        is_human: bool = True
    ) -> Optional[ChatMessage]:
        """Send a message in a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return None
        return session.add_message(sender, content, is_human)
        
    def get_agent_response(
        self,
        session_id: str,
        agent_name: str
    ) -> Optional[str]:
        """Get a response from an agent."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return None
        return session.get_agent_response(agent_name)
        
    def get_conversation_history(
        self,
        session_id: str,
        count: Optional[int] = None
    ) -> List[Dict]:
        """Get conversation history from a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return []
            
        messages = session.get_recent_messages(count) if count else session.conversation_history
        return [
            {
                "sender": msg.sender,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
                "is_human": msg.is_human,
            }
            for msg in messages
        ]
        
    def clear_history(self, session_id: str) -> bool:
        """Clear conversation history in a session."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return False
        session.clear_history()
        return True
        
    def conversation_round(self, session_id: str) -> List[Dict]:
        """Get responses from all agents in sequence."""
        session = self.session_manager.get_session(session_id)
        if not session:
            return []
            
        responses = []
        for agent_name in session.get_all_agent_names():
            response = session.get_agent_response(agent_name)
            if response:
                responses.append({
                    "agent_name": agent_name,
                    "content": response,
                    "timestamp": datetime.now().isoformat(),
                })
        return responses
