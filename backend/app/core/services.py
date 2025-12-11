"""
Service Layer for Multi-Agent Chat
Business logic and operations
"""

from typing import List, Dict, Optional, Set, Tuple
import random
from .models import (
    Agent,
    AgentPersonality,
    GroupChat,
    ChatMessage,
    AgentCreator,
    create_agent_from_preset,
    PREDEFINED_PERSONALITIES,
)


class AgentService:
    """Service for managing agents."""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        self.model_name = model_name
        self._agent_creator = None
        
    @property
    def agent_creator(self) -> AgentCreator:
        """Lazy-load agent creator when needed."""
        if self._agent_creator is None:
            self._agent_creator = AgentCreator(self.model_name)
        return self._agent_creator
    
    def create_preset_agent(self, preset_name: str) -> Optional[Agent]:
        """Create an agent from a predefined personality."""
        return create_agent_from_preset(preset_name, self.model_name)
    
    def create_custom_agent(
        self,
        name: str,
        role: str,
        personality_traits: str,
        speaking_style: str,
        background: str = ""
    ) -> Agent:
        """Create a custom agent with specified attributes."""
        personality = AgentPersonality(
            name=name,
            role=role,
            personality_traits=personality_traits,
            speaking_style=speaking_style,
            background=background
        )
        return Agent(personality, self.model_name)
    
    def create_agents_from_theme(
        self,
        theme: str,
        count: int = 2,
        language: str = None
    ) -> List[Agent]:
        """Auto-create agents based on a theme."""
        return self.agent_creator.create_agents(theme, count, language)
    
    def get_available_presets(self) -> Dict[str, AgentPersonality]:
        """Get all available predefined personalities."""
        return PREDEFINED_PERSONALITIES.copy()


class ChatService:
    """Service for managing group chats and conversations."""
    
    def __init__(self, chat_name: str = "Multi-Agent Chat"):
        self.chat = GroupChat(chat_name)
        
    def add_agent(self, agent: Agent):
        """Add an agent to the chat."""
        self.chat.add_agent(agent)
        
    def remove_agent(self, agent_name: str) -> bool:
        """Remove an agent from the chat. Returns True if successful."""
        if agent_name in self.chat.agents:
            self.chat.remove_agent(agent_name)
            return True
        return False
    
    def get_agent(self, agent_name: str) -> Optional[Agent]:
        """Get an agent by name."""
        return self.chat.agents.get(agent_name)
    
    def list_agents(self) -> Dict[str, Agent]:
        """Get all active agents."""
        return self.chat.agents.copy()
    
    def add_message(self, sender: str, content: str, is_human: bool = False) -> ChatMessage:
        """Add a message to the conversation."""
        return self.chat.add_message(sender, content, is_human)
    
    def get_agent_response(self, agent_name: str) -> Optional[str]:
        """Get a response from a specific agent."""
        return self.chat.get_agent_response(agent_name)
    
    def get_recent_messages(self, count: int = 10) -> List[ChatMessage]:
        """Get recent messages from the conversation."""
        return self.chat.get_recent_messages(count)
    
    def get_all_messages(self) -> List[ChatMessage]:
        """Get all messages from the conversation."""
        return self.chat.conversation_history.copy()
    
    def clear_history(self):
        """Clear conversation history."""
        self.chat.clear_history()
    
    def set_agents_language(self, language: str):
        """Set language for all agents in the chat."""
        for agent in self.chat.agents.values():
            agent.set_language(language)


class ConversationService:
    """Service for managing conversation flow and automatic discussions."""
    
    # Constants for auto conversation behavior
    RANDOM_PARTICIPATION_CHANCE = 0.3  # 30% chance for inactive agents to join
    ASK_USER_CHANCE = 0.6  # 60% chance to ask user for input after discussion
    USER_MENTION_CHANCE = 0.7  # 70% chance to @ user when asking
    
    def __init__(self, chat_service: ChatService):
        self.chat_service = chat_service
        
    def conversation_round(self) -> List[Tuple[str, str]]:
        """
        Get responses from all agents in sequence.
        Returns list of (agent_name, response) tuples.
        """
        responses = []
        for agent_name in self.chat_service.list_agents().keys():
            response = self.chat_service.get_agent_response(agent_name)
            if response:
                responses.append((agent_name, response))
        return responses
    
    def auto_conversation_round(
        self,
        rounds: int = 3,
        mentioned_agents: Optional[Set[str]] = None,
        username: str = "User"
    ) -> List[Tuple[str, str]]:
        """
        Run automatic conversation rounds with agents discussing among themselves.
        Returns list of (agent_name, response) tuples.
        """
        agents = self.chat_service.list_agents()
        if not agents:
            return []
        
        agent_list = list(agents.keys())
        all_responses = []
        
        for round_num in range(rounds):
            # Determine which agents should speak
            if mentioned_agents and round_num == 0:
                # First round: mentioned agents speak
                speakers = [a for a in mentioned_agents if a in agents]
            else:
                # Subsequent rounds: random selection with some speaking
                num_speakers = random.randint(1, min(3, len(agent_list)))
                speakers = random.sample(agent_list, num_speakers)
            
            # Add some randomness - occasionally let inactive agents join
            inactive = [a for a in agent_list if a not in speakers]
            if inactive and random.random() < self.RANDOM_PARTICIPATION_CHANCE:
                speakers.append(random.choice(inactive))
            
            for agent_name in speakers:
                response = self.chat_service.get_agent_response(agent_name)
                if response:
                    all_responses.append((agent_name, response))
        
        # After rounds, occasionally ask user for input
        if random.random() < self.ASK_USER_CHANCE and agent_list:
            asking_agent = random.choice(agent_list)
            user_mention = f"@{username}" if random.random() < self.USER_MENTION_CHANCE else ""
            # Get agent's language to determine prompt
            agent = agents[asking_agent]
            prompt_msg = f"{user_mention} What do you think?" if agent.language == 'en' else f"{user_mention} 你有什麼想法？"
            
            # Add a message from an agent asking for user's opinion
            self.chat_service.add_message(asking_agent, prompt_msg, is_human=False)
            all_responses.append((asking_agent, prompt_msg))
        
        return all_responses
    
    def get_responses_for_mentioned_agents(
        self,
        mentioned_agents: Set[str]
    ) -> List[Tuple[str, str]]:
        """
        Get responses from mentioned agents.
        Returns list of (agent_name, response) tuples.
        """
        responses = []
        agents = self.chat_service.list_agents()
        
        for agent_name in mentioned_agents:
            if agent_name in agents:
                response = self.chat_service.get_agent_response(agent_name)
                if response:
                    responses.append((agent_name, response))
        
        return responses
