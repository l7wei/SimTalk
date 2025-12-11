"""
Multi-Agent Chat Service
A LangChain-based service that enables multiple AI agents to communicate in a group chat.
"""

from typing import List, Dict, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage


# Default language
DEFAULT_LANGUAGE = 'zh'

# Language instruction mapping
LANGUAGE_INSTRUCTIONS = {
    'zh': 'Please respond in Traditional Chinese (繁體中文).',
    'en': 'Please respond in English.',
    'ja': 'Please respond in Japanese (日本語).',
    'es': 'Please respond in Spanish (Español).',
    'fr': 'Please respond in French (Français).'
}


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


class Agent:
    """An AI agent with a specific personality."""
    
    # Class constant for conversation history limit
    CONVERSATION_HISTORY_LIMIT = 10
    
    def __init__(self, personality: AgentPersonality, model_name: str = "gpt-3.5-turbo"):
        self.personality = personality
        self.name = personality.name
        self.llm = ChatOpenAI(model=model_name, temperature=0.8)
        self.system_prompt = personality.get_system_prompt()
        self.language = DEFAULT_LANGUAGE
        
    def set_language(self, language: str):
        """Set the agent's language for responses."""
        self.language = language
        # Update system prompt with language instruction
        lang_instruction = LANGUAGE_INSTRUCTIONS.get(
            language, 
            LANGUAGE_INSTRUCTIONS[DEFAULT_LANGUAGE]
        )
        
        self.system_prompt = self.personality.get_system_prompt() + f"\n\n{lang_instruction}"
        
    def generate_response(self, conversation_history: List[ChatMessage]) -> str:
        """Generate a response based on conversation history."""
        # Build message list for LLM
        messages = [SystemMessage(content=self.system_prompt)]
        
        # Add conversation history (last N messages for context)
        for msg in conversation_history[-self.CONVERSATION_HISTORY_LIMIT:]:
            if msg.is_human:
                messages.append(HumanMessage(content=f"{msg.sender}: {msg.content}"))
            else:
                if msg.sender == self.name:
                    messages.append(AIMessage(content=msg.content))
                else:
                    messages.append(HumanMessage(content=f"{msg.sender}: {msg.content}"))
        
        # Generate response
        response = self.llm.invoke(messages)
        return response.content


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
        
    def remove_agent(self, agent_name: str):
        """Remove an agent from the chat."""
        if agent_name in self.agents:
            del self.agents[agent_name]
            
    def add_message(self, sender: str, content: str, is_human: bool = False):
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


class AgentCreator:
    """Allows an agent to create other agents."""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        self.llm = ChatOpenAI(model=model_name, temperature=0.7)
        
    def create_agents(self, theme: str, count: int = 2, language: str = None) -> List[Agent]:
        """
        Create multiple agents based on a theme.
        
        Args:
            theme: The theme or scenario for the agents (e.g., "Renaissance artists", "Tech startup team")
            count: Number of agents to create
            language: Language for the agent creation (defaults to DEFAULT_LANGUAGE)
            
        Returns:
            List of created agents
        """
        if language is None:
            language = DEFAULT_LANGUAGE
            
        lang_instruction = LANGUAGE_INSTRUCTIONS.get(
            language,
            LANGUAGE_INSTRUCTIONS[DEFAULT_LANGUAGE]
        )
        
        prompt = f"""Create {count} distinct character profiles for a group chat scenario about: {theme}

For each character, provide:
1. Name
2. Role
3. Personality traits (comma-separated)
4. Speaking style
5. Brief background

Format each character as:
NAME: [name]
ROLE: [role]
PERSONALITY: [traits]
SPEAKING_STYLE: [style]
BACKGROUND: [background]

---

Make each character unique and interesting for conversation.
{lang_instruction}"""

        response = self.llm.invoke([HumanMessage(content=prompt)])
        agents = self._parse_agent_profiles(response.content)
        return agents[:count]
        
    def _parse_agent_profiles(self, text: str) -> List[Agent]:
        """Parse LLM response to create agent objects."""
        agents = []
        profiles = text.split("---")
        
        for profile in profiles:
            if not profile.strip():
                continue
                
            lines = [l.strip() for l in profile.strip().split("\n") if l.strip()]
            agent_data = {}
            
            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    key = key.strip().upper()
                    value = value.strip()
                    
                    if key == "NAME":
                        agent_data["name"] = value
                    elif key == "ROLE":
                        agent_data["role"] = value
                    elif key in ["PERSONALITY", "PERSONALITY TRAITS"]:
                        agent_data["personality"] = value
                    elif key in ["SPEAKING_STYLE", "SPEAKING STYLE"]:
                        agent_data["speaking_style"] = value
                    elif key == "BACKGROUND":
                        agent_data["background"] = value
            
            # Create agent if we have minimum required fields
            if all(k in agent_data for k in ["name", "role", "personality", "speaking_style"]):
                personality = AgentPersonality(
                    name=agent_data["name"],
                    role=agent_data["role"],
                    personality_traits=agent_data["personality"],
                    speaking_style=agent_data["speaking_style"],
                    background=agent_data.get("background", "")
                )
                agents.append(Agent(personality))
                
        return agents


# Predefined agent personalities
PREDEFINED_PERSONALITIES = {
    "davinci": AgentPersonality(
        name="Leonardo da Vinci",
        role="Renaissance polymath",
        personality_traits="curious, innovative, observant, philosophical, multidisciplinary",
        speaking_style="Thoughtful and inquisitive, often drawing connections between art, science, and nature",
        background="Italian Renaissance artist, scientist, and inventor known for the Mona Lisa and The Last Supper"
    ),
    "michelangelo": AgentPersonality(
        name="Michelangelo",
        role="Renaissance sculptor and painter",
        personality_traits="passionate, perfectionistic, intense, dedicated, spiritually minded",
        speaking_style="Direct and passionate, speaks with conviction about art and beauty",
        background="Italian Renaissance artist famous for the Sistine Chapel ceiling and the statue of David"
    ),
    "engineer": AgentPersonality(
        name="Alex Chen",
        role="Senior Software Engineer",
        personality_traits="analytical, detail-oriented, pragmatic, collaborative, problem-solver",
        speaking_style="Technical and precise, but approachable and open to discussion",
        background="Full-stack developer with 8 years of experience in building scalable systems"
    ),
    "designer": AgentPersonality(
        name="Maya Rodriguez",
        role="UX/UI Designer",
        personality_traits="creative, empathetic, user-focused, visual, communicative",
        speaking_style="Enthusiastic and visual, often references user needs and aesthetics",
        background="Design lead specializing in creating intuitive and beautiful user experiences"
    ),
    "product_manager": AgentPersonality(
        name="Jordan Kim",
        role="Product Manager",
        personality_traits="strategic, user-centric, decisive, communicative, data-driven",
        speaking_style="Balanced and strategic, focuses on goals and user value",
        background="Product manager with experience launching successful digital products"
    ),
}


def create_agent_from_preset(preset_name: str, model_name: str = "gpt-3.5-turbo") -> Optional[Agent]:
    """Create an agent from a predefined personality."""
    if preset_name.lower() in PREDEFINED_PERSONALITIES:
        personality = PREDEFINED_PERSONALITIES[preset_name.lower()]
        return Agent(personality, model_name)
    return None
