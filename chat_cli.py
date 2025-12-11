#!/usr/bin/env python3
"""
Multi-Agent Chat CLI
Command-line interface for the multi-agent chat service.
"""

import os
import sys
import click
from dotenv import load_dotenv
from colorama import init, Fore, Style
from typing import List, Optional
from multi_agent_chat import (
    GroupChat, Agent, AgentPersonality, AgentCreator,
    create_agent_from_preset, PREDEFINED_PERSONALITIES
)

# Initialize colorama for colored terminal output
init(autoreset=True)

# Load environment variables
load_dotenv()


class ChatCLI:
    """CLI interface for the multi-agent chat."""
    
    def __init__(self):
        self.chat = GroupChat("Multi-Agent Chat Room")
        self.model_name = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
        self._agent_creator = None  # Lazy initialization
        self.running = False
        
        # Color mapping for different speakers
        self.colors = [Fore.CYAN, Fore.MAGENTA, Fore.YELLOW, Fore.GREEN, Fore.BLUE]
        self.agent_colors = {}
    
    @property
    def agent_creator(self):
        """Lazy-load agent creator when needed."""
        if self._agent_creator is None:
            self._agent_creator = AgentCreator(self.model_name)
        return self._agent_creator
        
    def assign_color(self, agent_name: str) -> str:
        """Assign a color to an agent."""
        if agent_name not in self.agent_colors:
            color_index = len(self.agent_colors) % len(self.colors)
            self.agent_colors[agent_name] = self.colors[color_index]
        return self.agent_colors[agent_name]
        
    def print_message(self, sender: str, content: str, is_human: bool = False):
        """Print a formatted message."""
        if is_human:
            print(f"{Fore.WHITE}{Style.BRIGHT}[You] {sender}: {Style.RESET_ALL}{content}")
        else:
            color = self.assign_color(sender)
            print(f"{color}{Style.BRIGHT}[Agent] {sender}: {Style.RESET_ALL}{content}")
            
    def print_system(self, message: str):
        """Print a system message."""
        print(f"{Fore.RED}{Style.BRIGHT}[System] {message}{Style.RESET_ALL}")
        
    def print_help(self):
        """Print available commands."""
        help_text = """
Available commands:
  /help              - Show this help message
  /agents            - List all active agents
  /add <preset>      - Add a predefined agent (davinci, michelangelo, engineer, designer, product_manager)
  /create <theme> <count> - Auto-create agents based on a theme
  /custom            - Create a custom agent interactively
  /remove <name>     - Remove an agent from the chat
  /history [count]   - Show recent message history
  /clear             - Clear conversation history
  /next <agent>      - Get response from specific agent
  /round             - Get responses from all agents in sequence
  /quit              - Exit the chat
  
Just type your message to add it to the conversation!
        """
        print(f"{Fore.YELLOW}{help_text}{Style.RESET_ALL}")
        
    def list_agents(self):
        """List all active agents."""
        if not self.chat.agents:
            self.print_system("No agents in the chat yet.")
            return
            
        self.print_system(f"Active agents ({len(self.chat.agents)}):")
        for name, agent in self.chat.agents.items():
            color = self.assign_color(name)
            print(f"  {color}• {name} - {agent.personality.role}{Style.RESET_ALL}")
            
    def add_preset_agent(self, preset_name: str):
        """Add a predefined agent."""
        agent = create_agent_from_preset(preset_name, self.model_name)
        if agent:
            self.chat.add_agent(agent)
            self.print_system(f"Added {agent.name} to the chat!")
        else:
            available = ", ".join(PREDEFINED_PERSONALITIES.keys())
            self.print_system(f"Unknown preset. Available: {available}")
            
    def create_custom_agent(self):
        """Interactively create a custom agent."""
        self.print_system("Let's create a custom agent!")
        
        name = click.prompt("Agent name")
        role = click.prompt("Agent role")
        personality = click.prompt("Personality traits (comma-separated)")
        speaking_style = click.prompt("Speaking style")
        background = click.prompt("Background (optional)", default="")
        
        personality_obj = AgentPersonality(
            name=name,
            role=role,
            personality_traits=personality,
            speaking_style=speaking_style,
            background=background
        )
        
        agent = Agent(personality_obj, self.model_name)
        self.chat.add_agent(agent)
        self.print_system(f"Created and added {name} to the chat!")
        
    def auto_create_agents(self, theme: str, count: int = 2):
        """Auto-create agents based on a theme."""
        self.print_system(f"Creating {count} agents for theme: {theme}...")
        try:
            agents = self.agent_creator.create_agents(theme, count)
            for agent in agents:
                self.chat.add_agent(agent)
                self.print_system(f"Created agent: {agent.name} ({agent.personality.role})")
        except Exception as e:
            self.print_system(f"Error creating agents: {str(e)}")
            
    def remove_agent(self, agent_name: str):
        """Remove an agent from the chat."""
        if agent_name in self.chat.agents:
            self.chat.remove_agent(agent_name)
            self.print_system(f"Removed {agent_name} from the chat.")
        else:
            self.print_system(f"Agent '{agent_name}' not found.")
            
    def show_history(self, count: int = 10):
        """Show recent conversation history."""
        messages = self.chat.get_recent_messages(count)
        if not messages:
            self.print_system("No messages yet.")
            return
            
        self.print_system(f"Last {len(messages)} messages:")
        for msg in messages:
            self.print_message(msg.sender, msg.content, msg.is_human)
            
    def get_agent_response(self, agent_name: str):
        """Get response from a specific agent."""
        if agent_name not in self.chat.agents:
            self.print_system(f"Agent '{agent_name}' not found.")
            return
            
        try:
            response = self.chat.get_agent_response(agent_name)
            if response:
                self.print_message(agent_name, response)
        except Exception as e:
            self.print_system(f"Error getting response: {str(e)}")
            
    def conversation_round(self):
        """Get responses from all agents in sequence."""
        if not self.chat.agents:
            self.print_system("No agents available for conversation round.")
            return
            
        self.print_system("Starting conversation round...")
        for agent_name in self.chat.agents.keys():
            try:
                response = self.chat.get_agent_response(agent_name)
                if response:
                    self.print_message(agent_name, response)
            except Exception as e:
                self.print_system(f"Error from {agent_name}: {str(e)}")
                
    def process_command(self, user_input: str) -> bool:
        """Process a user command. Returns False if should quit."""
        parts = user_input.strip().split(maxsplit=2)
        command = parts[0].lower()
        
        if command == "/quit":
            return False
        elif command == "/help":
            self.print_help()
        elif command == "/agents":
            self.list_agents()
        elif command == "/add":
            if len(parts) < 2:
                self.print_system("Usage: /add <preset_name>")
            else:
                self.add_preset_agent(parts[1])
        elif command == "/create":
            if len(parts) < 2:
                self.print_system("Usage: /create <theme> [count]")
            else:
                theme = parts[1]
                try:
                    count = int(parts[2]) if len(parts) > 2 else 2
                    self.auto_create_agents(theme, count)
                except ValueError:
                    self.print_system("Error: count must be a valid integer")
        elif command == "/custom":
            self.create_custom_agent()
        elif command == "/remove":
            if len(parts) < 2:
                self.print_system("Usage: /remove <agent_name>")
            else:
                self.remove_agent(parts[1])
        elif command == "/history":
            try:
                count = int(parts[1]) if len(parts) > 1 else 10
                self.show_history(count)
            except ValueError:
                self.print_system("Error: count must be a valid integer")
        elif command == "/clear":
            self.chat.clear_history()
            self.print_system("Conversation history cleared.")
        elif command == "/next":
            if len(parts) < 2:
                self.print_system("Usage: /next <agent_name>")
            else:
                self.get_agent_response(parts[1])
        elif command == "/round":
            self.conversation_round()
        else:
            self.print_system(f"Unknown command: {command}. Type /help for available commands.")
            
        return True
        
    def run(self):
        """Run the interactive chat CLI."""
        self.print_system("Welcome to Multi-Agent Chat Service!")
        self.print_system("Type /help for available commands.")
        print()
        
        # Check for API key
        if not os.getenv("OPENAI_API_KEY"):
            self.print_system("Warning: OPENAI_API_KEY not found in environment.")
            self.print_system("Please set it in .env file or environment variables.")
            print()
        
        self.running = True
        
        while self.running:
            try:
                user_input = input(f"{Fore.WHITE}{Style.BRIGHT}> {Style.RESET_ALL}").strip()
                
                if not user_input:
                    continue
                    
                # Handle commands
                if user_input.startswith("/"):
                    if not self.process_command(user_input):
                        break
                else:
                    # Add user message to conversation
                    username = os.getenv("USER", "User")
                    self.chat.add_message(username, user_input, is_human=True)
                    self.print_message(username, user_input, is_human=True)
                    
            except KeyboardInterrupt:
                print()
                self.print_system("Interrupted. Type /quit to exit.")
            except EOFError:
                break
            except Exception as e:
                self.print_system(f"Error: {str(e)}")
                
        self.print_system("Thanks for chatting! Goodbye!")


@click.command()
@click.option('--quick-start', type=str, help='Quick start with a preset scenario (renaissance, tech_team)')
def main(quick_start):
    """Multi-Agent Chat Service - Interactive CLI for group conversations with AI agents."""
    
    cli = ChatCLI()
    
    # Quick start scenarios
    if quick_start:
        if quick_start == "renaissance":
            cli.print_system("Loading Renaissance Artists scenario...")
            cli.add_preset_agent("davinci")
            cli.add_preset_agent("michelangelo")
            cli.chat.add_message("System", "What are your thoughts on the relationship between art and science?", is_human=True)
        elif quick_start == "tech_team":
            cli.print_system("Loading Tech Team scenario...")
            cli.add_preset_agent("engineer")
            cli.add_preset_agent("designer")
            cli.add_preset_agent("product_manager")
            cli.chat.add_message("System", "Let's discuss how to improve our app's user experience.", is_human=True)
        else:
            cli.print_system(f"Unknown quick start: {quick_start}")
    
    cli.run()


if __name__ == "__main__":
    main()
