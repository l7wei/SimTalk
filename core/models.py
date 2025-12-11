"""
Data models for the multi-agent chat system.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class AgentPersonality:
    """Defines an agent's personality and characteristics."""
    name: str
    role: str
    personality_traits: str
    speaking_style: str
    background: str = ""
    
    def get_system_prompt(self) -> str:
        """Generate system prompt based on personality."""
        prompt = f"""You are {self.name}, a {self.role}.

Personality: {self.personality_traits}
Speaking Style: {self.speaking_style}"""
        
        if self.background:
            prompt += f"\nBackground: {self.background}"
            
        prompt += """

You are participating in a group chat with other agents and potentially human users. 
When responding:
1. Stay in character based on your personality
2. Engage naturally with others in the conversation
3. Reference previous messages when relevant
4. Keep responses concise but meaningful (2-4 sentences typically)
5. Show your unique perspective based on your background and role
"""
        return prompt


@dataclass
class ChatMessage:
    """Represents a message in the group chat."""
    sender: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    is_human: bool = False
    
    def format(self) -> str:
        """Format message for display."""
        time_str = self.timestamp.strftime("%H:%M:%S")
        prefix = "[Human]" if self.is_human else "[Agent]"
        return f"{prefix} {time_str} {self.sender}: {self.content}"


@dataclass
class ChatSession:
    """Represents a chat session with metadata."""
    session_id: str
    name: str
    created_at: datetime = field(default_factory=datetime.now)
    active: bool = True
    language: str = "zh"
    metadata: dict = field(default_factory=dict)
