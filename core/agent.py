"""
Agent-related logic for the multi-agent chat system.
"""

from typing import List, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from .models import AgentPersonality, ChatMessage
from .constants import (
    DEFAULT_LANGUAGE,
    LANGUAGE_INSTRUCTIONS,
    CONVERSATION_HISTORY_LIMIT,
)


class Agent:
    """An AI agent with a specific personality."""
    
    def __init__(self, personality: AgentPersonality, model_name: str = "gpt-3.5-turbo"):
        self.personality = personality
        self.name = personality.name
        self.model_name = model_name
        self._llm = None  # Lazy initialization
        self.system_prompt = personality.get_system_prompt()
        self.language = DEFAULT_LANGUAGE
    
    @property
    def llm(self):
        """Lazy-load the LLM to avoid requiring API key during initialization."""
        if self._llm is None:
            self._llm = ChatOpenAI(model=self.model_name, temperature=0.8)
        return self._llm
        
    def set_language(self, language: str):
        """Set the agent's language for responses."""
        self.language = language
        lang_instruction = LANGUAGE_INSTRUCTIONS.get(
            language, 
            LANGUAGE_INSTRUCTIONS[DEFAULT_LANGUAGE]
        )
        self.system_prompt = self.personality.get_system_prompt() + f"\n\n{lang_instruction}"
        
    def generate_response(self, conversation_history: List[ChatMessage]) -> str:
        """Generate a response based on conversation history."""
        messages = [SystemMessage(content=self.system_prompt)]
        
        # Add conversation history (last N messages for context)
        for msg in conversation_history[-CONVERSATION_HISTORY_LIMIT:]:
            if msg.is_human:
                messages.append(HumanMessage(content=f"{msg.sender}: {msg.content}"))
            else:
                if msg.sender == self.name:
                    messages.append(AIMessage(content=msg.content))
                else:
                    messages.append(HumanMessage(content=f"{msg.sender}: {msg.content}"))
        
        response = self.llm.invoke(messages)
        return response.content


class AgentCreator:
    """Allows creating agents dynamically based on themes."""
    
    def __init__(self, model_name: str = "gpt-3.5-turbo"):
        self.model_name = model_name
        self._llm = None  # Lazy initialization
    
    @property
    def llm(self):
        """Lazy-load the LLM to avoid requiring API key during initialization."""
        if self._llm is None:
            self._llm = ChatOpenAI(model=self.model_name, temperature=0.7)
        return self._llm
        
    def create_agents(self, theme: str, count: int = 2, language: Optional[str] = None) -> List[Agent]:
        """
        Create multiple agents based on a theme.
        
        Args:
            theme: The theme or scenario for the agents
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


def create_agent_from_preset(preset_name: str, model_name: str = "gpt-3.5-turbo") -> Optional[Agent]:
    """Create an agent from a predefined personality."""
    from .constants import PREDEFINED_PERSONALITIES
    
    if preset_name.lower() in PREDEFINED_PERSONALITIES:
        personality = PREDEFINED_PERSONALITIES[preset_name.lower()]
        return Agent(personality, model_name)
    return None
