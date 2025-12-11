#!/usr/bin/env python3
"""
Example usage of the Multi-Agent Chat API.
Demonstrates various API features and use cases.
"""

import requests
import time
import json
from typing import Dict, List


class MultiAgentChatClient:
    """Client for interacting with the Multi-Agent Chat API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        
    def create_session(self, name: str = "Chat Session", language: str = "zh") -> Dict:
        """Create a new chat session."""
        response = requests.post(
            f"{self.base_url}/sessions",
            json={"name": name, "language": language}
        )
        response.raise_for_status()
        return response.json()
    
    def list_sessions(self) -> List[Dict]:
        """List all sessions."""
        response = requests.get(f"{self.base_url}/sessions")
        response.raise_for_status()
        return response.json()
    
    def add_preset_agent(self, session_id: str, preset_name: str) -> Dict:
        """Add a preset agent to a session."""
        response = requests.post(
            f"{self.base_url}/sessions/{session_id}/agents/preset",
            json={"preset_name": preset_name, "model_name": "gpt-3.5-turbo"}
        )
        response.raise_for_status()
        return response.json()
    
    def add_custom_agent(self, session_id: str, agent_data: Dict) -> Dict:
        """Add a custom agent to a session."""
        response = requests.post(
            f"{self.base_url}/sessions/{session_id}/agents/custom",
            json=agent_data
        )
        response.raise_for_status()
        return response.json()
    
    def create_agents(self, session_id: str, theme: str, count: int = 2) -> List[Dict]:
        """Auto-create agents based on a theme."""
        response = requests.post(
            f"{self.base_url}/sessions/{session_id}/agents/create",
            json={"theme": theme, "count": count}
        )
        response.raise_for_status()
        return response.json()
    
    def list_agents(self, session_id: str) -> List[Dict]:
        """List all agents in a session."""
        response = requests.get(f"{self.base_url}/sessions/{session_id}/agents")
        response.raise_for_status()
        return response.json()
    
    def send_message(self, session_id: str, sender: str, content: str, is_human: bool = True) -> Dict:
        """Send a message in a session."""
        response = requests.post(
            f"{self.base_url}/sessions/{session_id}/chat/message",
            json={"sender": sender, "content": content, "is_human": is_human}
        )
        response.raise_for_status()
        return response.json()
    
    def get_agent_response(self, session_id: str, agent_name: str) -> Dict:
        """Get a response from a specific agent."""
        response = requests.post(
            f"{self.base_url}/sessions/{session_id}/chat/agent-response",
            json={"agent_name": agent_name}
        )
        response.raise_for_status()
        return response.json()
    
    def conversation_round(self, session_id: str) -> List[Dict]:
        """Get responses from all agents."""
        response = requests.post(f"{self.base_url}/sessions/{session_id}/chat/round")
        response.raise_for_status()
        return response.json()
    
    def get_history(self, session_id: str, count: int = None) -> List[Dict]:
        """Get conversation history."""
        params = {"count": count} if count else {}
        response = requests.get(
            f"{self.base_url}/sessions/{session_id}/chat/history",
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    def list_presets(self) -> List[Dict]:
        """List available preset agents."""
        response = requests.get(f"{self.base_url}/presets")
        response.raise_for_status()
        return response.json()


def example_1_basic_usage():
    """Example 1: Basic API usage."""
    print("=" * 60)
    print("Example 1: Basic Usage")
    print("=" * 60)
    
    client = MultiAgentChatClient()
    
    # Create a session
    print("\n1. Creating a chat session...")
    session = client.create_session(name="Tech Team Discussion", language="en")
    session_id = session["session_id"]
    print(f"   Created session: {session_id}")
    
    # Add preset agents
    print("\n2. Adding preset agents...")
    for preset in ["engineer", "designer", "product_manager"]:
        agent = client.add_preset_agent(session_id, preset)
        print(f"   Added: {agent['name']} ({agent['role']})")
    
    # Send a message
    print("\n3. Sending a message...")
    message = "How can we improve our mobile app's user experience?"
    msg = client.send_message(session_id, "User", message)
    print(f"   User: {message}")
    
    # Get responses from all agents
    print("\n4. Getting agent responses...")
    responses = client.conversation_round(session_id)
    for resp in responses:
        print(f"\n   {resp['agent_name']}:")
        print(f"   {resp['content']}")
    
    print("\n" + "=" * 60)


def example_2_custom_agents():
    """Example 2: Creating custom agents."""
    print("=" * 60)
    print("Example 2: Custom Agents")
    print("=" * 60)
    
    client = MultiAgentChatClient()
    
    # Create session
    session = client.create_session(name="Custom Agents Chat", language="en")
    session_id = session["session_id"]
    print(f"\nCreated session: {session_id}")
    
    # Add custom agent
    print("\n1. Adding custom agent...")
    custom_agent = {
        "name": "Marie Curie",
        "role": "Pioneering Scientist",
        "personality_traits": "determined, curious, meticulous, groundbreaking",
        "speaking_style": "Scientific and precise, yet passionate about discovery",
        "background": "First woman to win a Nobel Prize, discovered radium and polonium"
    }
    agent = client.add_custom_agent(session_id, custom_agent)
    print(f"   Added: {agent['name']}")
    
    # Auto-create agents
    print("\n2. Auto-creating scientists...")
    agents = client.create_agents(session_id, "Famous physicists", count=2)
    for agent in agents:
        print(f"   Created: {agent['name']} ({agent['role']})")
    
    # Start conversation
    print("\n3. Starting conversation...")
    client.send_message(session_id, "User", "What inspired your greatest discoveries?")
    
    responses = client.conversation_round(session_id)
    for resp in responses:
        print(f"\n   {resp['agent_name']}:")
        print(f"   {resp['content'][:200]}...")
    
    print("\n" + "=" * 60)


def example_3_session_management():
    """Example 3: Managing multiple sessions."""
    print("=" * 60)
    print("Example 3: Session Management")
    print("=" * 60)
    
    client = MultiAgentChatClient()
    
    # Create multiple sessions
    print("\n1. Creating multiple sessions...")
    sessions = []
    for name in ["Renaissance Art", "Tech Innovation", "Space Exploration"]:
        session = client.create_session(name=name, language="en")
        sessions.append(session)
        print(f"   Created: {session['name']} ({session['session_id']})")
    
    # List all sessions
    print("\n2. Listing all sessions...")
    all_sessions = client.list_sessions()
    print(f"   Total sessions: {len(all_sessions)}")
    for s in all_sessions:
        print(f"   - {s['name']} (Language: {s['language']})")
    
    print("\n" + "=" * 60)


def example_4_preset_agents():
    """Example 4: Exploring preset agents."""
    print("=" * 60)
    print("Example 4: Preset Agents")
    print("=" * 60)
    
    client = MultiAgentChatClient()
    
    # List available presets
    print("\n1. Available preset agents:")
    presets = client.list_presets()
    for preset in presets:
        print(f"\n   {preset['preset_name']}: {preset['name']}")
        print(f"   Role: {preset['role']}")
        print(f"   Traits: {preset['personality_traits']}")
    
    print("\n" + "=" * 60)


def example_5_conversation_flow():
    """Example 5: Full conversation flow."""
    print("=" * 60)
    print("Example 5: Complete Conversation Flow")
    print("=" * 60)
    
    client = MultiAgentChatClient()
    
    # Setup
    session = client.create_session(name="Philosophy Discussion", language="en")
    session_id = session["session_id"]
    
    # Add agents
    client.add_preset_agent(session_id, "davinci")
    client.add_preset_agent(session_id, "michelangelo")
    
    print("\n1. Starting conversation...")
    
    # Multi-turn conversation
    questions = [
        "What is the relationship between art and science?",
        "How does beauty inspire innovation?",
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\n--- Turn {i} ---")
        print(f"User: {question}")
        
        client.send_message(session_id, "User", question)
        responses = client.conversation_round(session_id)
        
        for resp in responses:
            print(f"\n{resp['agent_name']}:")
            print(f"{resp['content']}")
        
        time.sleep(1)  # Brief pause between turns
    
    # Show conversation history
    print("\n\n2. Conversation History:")
    history = client.get_history(session_id)
    print(f"   Total messages: {len(history)}")
    
    print("\n" + "=" * 60)


def main():
    """Run all examples."""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║      Multi-Agent Chat API - Example Usage                 ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print("\n")
    print("Make sure the API server is running:")
    print("  python -m api.main")
    print("\n")
    
    try:
        # Test connection
        response = requests.get("http://localhost:8000/health")
        response.raise_for_status()
        print("✓ API server is running\n")
        
        # Run examples
        example_4_preset_agents()  # Start with listing presets
        time.sleep(2)
        
        example_1_basic_usage()
        time.sleep(2)
        
        example_2_custom_agents()
        time.sleep(2)
        
        example_3_session_management()
        time.sleep(2)
        
        # Uncomment to run the full conversation (requires API key)
        # example_5_conversation_flow()
        
        print("\n")
        print("╔════════════════════════════════════════════════════════════╗")
        print("║      All examples completed successfully!                 ║")
        print("╚════════════════════════════════════════════════════════════╝")
        print("\n")
        
    except requests.exceptions.ConnectionError:
        print("✗ Error: Cannot connect to API server")
        print("  Please start the server with: python -m api.main")
    except Exception as e:
        print(f"✗ Error: {e}")


if __name__ == "__main__":
    main()
