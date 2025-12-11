"""
Chat management logic for the multi-agent chat system.
"""

from typing import Dict, List, Optional
from .models import ChatMessage
from .agent import Agent


class GroupChat:
    """Manages a group chat with multiple agents."""
    
    def __init__(self, name: str = "Multi-Agent Chat"):
        self.name = name
        self.agents: Dict[str, Agent] = {}
        self.conversation_history: List[ChatMessage] = []
        self.active = False
        
    def add_agent(self, agent: Agent):
        """Add an agent to the chat."""
        self.agents[agent.name] = agent
        
    def remove_agent(self, agent_name: str) -> bool:
        """Remove an agent from the chat. Returns True if successful."""
        if agent_name in self.agents:
            del self.agents[agent_name]
            return True
        return False
            
    def add_message(self, sender: str, content: str, is_human: bool = False) -> ChatMessage:
        """Add a message to the conversation history."""
        msg = ChatMessage(sender=sender, content=content, is_human=is_human)
        self.conversation_history.append(msg)
        return msg
        
    def get_agent_response(self, agent_name: str) -> Optional[str]:
        """Get a response from a specific agent."""
        if agent_name not in self.agents:
            return None
        
        agent = self.agents[agent_name]
        response = agent.generate_response(self.conversation_history)
        self.add_message(agent_name, response, is_human=False)
        return response
        
    def get_recent_messages(self, count: int = 10) -> List[ChatMessage]:
        """Get recent messages from the conversation."""
        return self.conversation_history[-count:]
        
    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        
    def get_all_agent_names(self) -> List[str]:
        """Get list of all agent names in the chat."""
        return list(self.agents.keys())
