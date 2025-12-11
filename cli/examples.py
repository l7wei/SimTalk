#!/usr/bin/env python3
"""
Example script demonstrating programmatic usage of the multi-agent chat service.
"""

import os
from dotenv import load_dotenv
from multi_agent_chat import (
    GroupChat, Agent, AgentPersonality, AgentCreator,
    create_agent_from_preset
)

# Load environment variables
load_dotenv()


def example_preset_agents():
    """Example: Using preset agents for Renaissance artists dialogue."""
    print("=" * 60)
    print("Example 1: Renaissance Artists Dialogue")
    print("=" * 60)
    
    # Create a group chat
    chat = GroupChat("Renaissance Salon")
    
    # Add preset agents
    davinci = create_agent_from_preset("davinci")
    michelangelo = create_agent_from_preset("michelangelo")
    
    chat.add_agent(davinci)
    chat.add_agent(michelangelo)
    
    # Start conversation
    chat.add_message("Host", "What are your thoughts on the relationship between art and science?", is_human=True)
    
    # Get responses
    print("\n[Host]: What are your thoughts on the relationship between art and science?\n")
    
    response1 = chat.get_agent_response("Leonardo da Vinci")
    print(f"[Leonardo da Vinci]: {response1}\n")
    
    response2 = chat.get_agent_response("Michelangelo")
    print(f"[Michelangelo]: {response2}\n")
    
    response3 = chat.get_agent_response("Leonardo da Vinci")
    print(f"[Leonardo da Vinci]: {response3}\n")


def example_custom_agent():
    """Example: Creating a custom agent."""
    print("=" * 60)
    print("Example 2: Custom Agent - Einstein")
    print("=" * 60)
    
    # Create custom personality
    einstein_personality = AgentPersonality(
        name="Albert Einstein",
        role="Theoretical Physicist",
        personality_traits="curious, imaginative, thoughtful, humble",
        speaking_style="Uses thought experiments and analogies, speaks with wonder about the universe",
        background="Developer of the theory of relativity, Nobel Prize winner in Physics"
    )
    
    # Create agent
    einstein = Agent(einstein_personality)
    
    # Create a chat
    chat = GroupChat("Physics Discussion")
    chat.add_agent(einstein)
    
    # Ask a question
    chat.add_message("Student", "What is the nature of time?", is_human=True)
    
    print("\n[Student]: What is the nature of time?\n")
    
    response = chat.get_agent_response("Albert Einstein")
    print(f"[Albert Einstein]: {response}\n")


def example_auto_create_agents():
    """Example: Auto-creating agents based on a theme."""
    print("=" * 60)
    print("Example 3: Auto-Created Agents - Greek Philosophers")
    print("=" * 60)
    
    # Create agent creator
    creator = AgentCreator()
    
    # Auto-create agents
    print("\nCreating agents based on theme: Ancient Greek philosophers...\n")
    agents = creator.create_agents("Ancient Greek philosophers", count=3)
    
    # Create chat and add agents
    chat = GroupChat("Philosophy Symposium")
    for agent in agents:
        chat.add_agent(agent)
        print(f"Created: {agent.name} - {agent.personality.role}")
    
    # Start discussion
    chat.add_message("Moderator", "What is the meaning of a good life?", is_human=True)
    
    print("\n[Moderator]: What is the meaning of a good life?\n")
    
    # Get responses from all agents
    for agent in agents:
        response = chat.get_agent_response(agent.name)
        print(f"[{agent.name}]: {response}\n")


def example_tech_team():
    """Example: Tech team discussion."""
    print("=" * 60)
    print("Example 4: Tech Team Discussion")
    print("=" * 60)
    
    # Create a group chat
    chat = GroupChat("Product Planning Meeting")
    
    # Add team members
    engineer = create_agent_from_preset("engineer")
    designer = create_agent_from_preset("designer")
    pm = create_agent_from_preset("product_manager")
    
    chat.add_agent(engineer)
    chat.add_agent(designer)
    chat.add_agent(pm)
    
    # Start discussion
    chat.add_message("CEO", "We need to improve our mobile app's user experience. What should be our priorities?", is_human=True)
    
    print("\n[CEO]: We need to improve our mobile app's user experience. What should be our priorities?\n")
    
    # Get responses
    response1 = chat.get_agent_response("Jordan Kim")
    print(f"[Jordan Kim - PM]: {response1}\n")
    
    response2 = chat.get_agent_response("Maya Rodriguez")
    print(f"[Maya Rodriguez - Designer]: {response2}\n")
    
    response3 = chat.get_agent_response("Alex Chen")
    print(f"[Alex Chen - Engineer]: {response3}\n")
    
    # Continue discussion
    chat.add_message("CEO", "Great ideas! How long would it take to implement these changes?", is_human=True)
    print("[CEO]: Great ideas! How long would it take to implement these changes?\n")
    
    response4 = chat.get_agent_response("Alex Chen")
    print(f"[Alex Chen - Engineer]: {response4}\n")


def main():
    """Run all examples."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not found!")
        print("Please set it in .env file or environment variables.")
        print("Examples will not work without a valid API key.\n")
        return
    
    print("\n" + "=" * 60)
    print("Multi-Agent Chat Service - Example Demonstrations")
    print("=" * 60 + "\n")
    
    try:
        # Run examples
        example_preset_agents()
        print("\n")
        
        example_custom_agent()
        print("\n")
        
        example_auto_create_agents()
        print("\n")
        
        example_tech_team()
        
    except Exception as e:
        print(f"\nError running examples: {str(e)}")
        print("Make sure you have set up your OPENAI_API_KEY correctly.")


if __name__ == "__main__":
    main()
