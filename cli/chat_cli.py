#!/usr/bin/env python3
"""
Multi-Agent Chat CLI
Command-line interface for the multi-agent chat service.
"""

import os
import sys
import click
import time
import random
import re
from dotenv import load_dotenv
from colorama import init, Fore, Style
from typing import List, Optional, Set
from multi_agent_chat import (
    GroupChat, Agent, AgentPersonality, AgentCreator,
    create_agent_from_preset, PREDEFINED_PERSONALITIES,
    DEFAULT_LANGUAGE
)

# Initialize colorama for colored terminal output
init(autoreset=True)

# Load environment variables
load_dotenv()

# Supported languages
LANGUAGES = {
    'en': 'English',
    'zh': '中文',
    'ja': '日本語',
    'es': 'Español',
    'fr': 'Français'
}

# Auto conversation mode constants
RANDOM_PARTICIPATION_CHANCE = 0.3  # 30% chance for inactive agents to join
ASK_USER_CHANCE = 0.6  # 60% chance to ask user for input after discussion
USER_MENTION_CHANCE = 0.7  # 70% chance to @ user when asking

# Regex pattern for @ mentions: matches @"quoted name" or @identifier
# Identifiers can contain letters, numbers, underscores, and spaces (but not at start)
MENTION_PATTERN = r'@"([^"]+)"|@([a-zA-Z_][\w\s]*?)(?=\s|$|[^\w\s])'


class ChatCLI:
    """CLI interface for the multi-agent chat."""
    
    def __init__(self):
        self.chat = GroupChat("Multi-Agent Chat Room")
        self.model_name = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
        self._agent_creator = None  # Lazy initialization
        self.running = False
        self.auto_mode = False  # Auto conversation mode
        self.auto_rounds = 3  # Number of auto rounds before asking user
        self.language = DEFAULT_LANGUAGE
        self.username = os.getenv("USER", "User")
        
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
        if self.language == 'zh':
            help_text = """
可用指令：
  /help              - 顯示此幫助訊息
  /agents            - 列出所有活躍的代理
  /add <preset>      - 添加預設代理 (davinci, michelangelo, engineer, designer, product_manager)
  /create <theme> <count> - 根據主題自動創建代理
  /custom            - 互動式創建自訂代理
  /remove <name>     - 移除指定代理
  /history [count]   - 顯示最近的訊息歷史
  /clear             - 清除對話歷史
  /next <agent>      - 獲取指定代理的回應
  /round             - 所有代理依序回應
  /auto [on|off]     - 開啟/關閉自動對話模式
  /language <code>   - 設定語言 (en, zh, ja, es, fr)
  /quit              - 退出聊天
  
使用 @agent_name 來提及特定代理
直接輸入訊息即可加入對話！
        """
        else:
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
  /auto [on|off]     - Toggle auto conversation mode
  /language <code>   - Set language (en, zh, ja, es, fr)
  /quit              - Exit the chat
  
Use @agent_name to mention specific agents
Just type your message to join the conversation!
        """
        print(f"{Fore.YELLOW}{help_text}{Style.RESET_ALL}")
        
    def list_agents(self):
        """List all active agents."""
        if not self.chat.agents:
            msg = "聊天室中還沒有代理。" if self.language == 'zh' else "No agents in the chat yet."
            self.print_system(msg)
            return
        
        msg = f"活躍代理 ({len(self.chat.agents)}):" if self.language == 'zh' else f"Active agents ({len(self.chat.agents)}):"
        self.print_system(msg)
        for name, agent in self.chat.agents.items():
            color = self.assign_color(name)
            print(f"  {color}• {name} - {agent.personality.role}{Style.RESET_ALL}")
            
    def add_preset_agent(self, preset_name: str):
        """Add a predefined agent."""
        agent = create_agent_from_preset(preset_name, self.model_name)
        if agent:
            agent.set_language(self.language)  # Set agent language
            self.chat.add_agent(agent)
            msg = f"已將 {agent.name} 加入聊天！" if self.language == 'zh' else f"Added {agent.name} to the chat!"
            self.print_system(msg)
        else:
            available = ", ".join(PREDEFINED_PERSONALITIES.keys())
            msg = f"未知的預設。可用的預設：{available}" if self.language == 'zh' else f"Unknown preset. Available: {available}"
            self.print_system(msg)
            
    def create_custom_agent(self):
        """Interactively create a custom agent."""
        msg = "讓我們創建一個自訂代理！" if self.language == 'zh' else "Let's create a custom agent!"
        self.print_system(msg)
        
        name_prompt = "代理名稱" if self.language == 'zh' else "Agent name"
        role_prompt = "代理角色" if self.language == 'zh' else "Agent role"
        personality_prompt = "個性特徵（逗號分隔）" if self.language == 'zh' else "Personality traits (comma-separated)"
        style_prompt = "說話風格" if self.language == 'zh' else "Speaking style"
        bg_prompt = "背景（可選）" if self.language == 'zh' else "Background (optional)"
        
        name = click.prompt(name_prompt)
        role = click.prompt(role_prompt)
        personality = click.prompt(personality_prompt)
        speaking_style = click.prompt(style_prompt)
        background = click.prompt(bg_prompt, default="")
        
        personality_obj = AgentPersonality(
            name=name,
            role=role,
            personality_traits=personality,
            speaking_style=speaking_style,
            background=background
        )
        
        agent = Agent(personality_obj, self.model_name)
        agent.set_language(self.language)  # Set agent language
        self.chat.add_agent(agent)
        msg = f"已創建並加入 {name}！" if self.language == 'zh' else f"Created and added {name} to the chat!"
        self.print_system(msg)
        
    def auto_create_agents(self, theme: str, count: int = 2):
        """Auto-create agents based on a theme."""
        msg = f"正在為主題「{theme}」創建 {count} 個代理..." if self.language == 'zh' else f"Creating {count} agents for theme: {theme}..."
        self.print_system(msg)
        try:
            agents = self.agent_creator.create_agents(theme, count, self.language)
            for agent in agents:
                agent.set_language(self.language)  # Set agent language
                self.chat.add_agent(agent)
                msg = f"已創建代理：{agent.name} ({agent.personality.role})" if self.language == 'zh' else f"Created agent: {agent.name} ({agent.personality.role})"
                self.print_system(msg)
        except Exception as e:
            msg = f"創建代理時出錯：{str(e)}" if self.language == 'zh' else f"Error creating agents: {str(e)}"
            self.print_system(msg)
            
    def remove_agent(self, agent_name: str):
        """Remove an agent from the chat."""
        if agent_name in self.chat.agents:
            self.chat.remove_agent(agent_name)
            msg = f"已將 {agent_name} 移出聊天室。" if self.language == 'zh' else f"Removed {agent_name} from the chat."
            self.print_system(msg)
        else:
            msg = f"找不到代理「{agent_name}」。" if self.language == 'zh' else f"Agent '{agent_name}' not found."
            self.print_system(msg)
    
    def extract_mentions(self, text: str) -> Set[str]:
        """Extract @mentions from text."""
        matches = re.findall(MENTION_PATTERN, text)
        mentions = set()
        for match in matches:
            # match is a tuple, get the non-empty group
            mention = match[0] if match[0] else match[1]
            mentions.add(mention)
        return mentions
    
    def set_language(self, lang_code: str):
        """Set the interface language."""
        if lang_code in LANGUAGES:
            self.language = lang_code
            # Update all existing agents' language
            for agent in self.chat.agents.values():
                agent.set_language(lang_code)
            msg = f"語言已設定為：{LANGUAGES[lang_code]}" if lang_code == 'zh' else f"Language set to: {LANGUAGES[lang_code]}"
            self.print_system(msg)
        else:
            available = ", ".join([f"{code} ({name})" for code, name in LANGUAGES.items()])
            msg = f"不支援的語言代碼。可用的：{available}" if self.language == 'zh' else f"Unsupported language code. Available: {available}"
            self.print_system(msg)
    
    def auto_conversation_round(self, rounds: int = 3, mentioned_agents: Set[str] = None):
        """Run automatic conversation rounds with agents discussing among themselves."""
        if not self.chat.agents:
            return
        
        agent_list = list(self.chat.agents.keys())
        
        for round_num in range(rounds):
            # Determine which agents should speak
            if mentioned_agents and round_num == 0:
                # First round: mentioned agents speak
                speakers = [a for a in mentioned_agents if a in self.chat.agents]
            else:
                # Subsequent rounds: random selection with some speaking
                num_speakers = random.randint(1, min(3, len(agent_list)))
                speakers = random.sample(agent_list, num_speakers)
            
            # Add some randomness - occasionally let inactive agents join
            inactive = [a for a in agent_list if a not in speakers]
            if inactive and random.random() < RANDOM_PARTICIPATION_CHANCE:
                speakers.append(random.choice(inactive))
            
            for agent_name in speakers:
                try:
                    response = self.chat.get_agent_response(agent_name)
                    if response:
                        self.print_message(agent_name, response)
                        time.sleep(0.5)  # Small delay for readability
                except Exception as e:
                    msg = f"從 {agent_name} 獲取回應時出錯：{str(e)}" if self.language == 'zh' else f"Error from {agent_name}: {str(e)}"
                    self.print_system(msg)
        
        # After rounds, occasionally ask user for input
        if random.random() < ASK_USER_CHANCE:
            asking_agent = random.choice(agent_list)
            user_mention = f"@{self.username}" if random.random() < USER_MENTION_CHANCE else ""
            prompt_msg = f"{user_mention} What do you think?" if self.language == 'en' else f"{user_mention} 你有什麼想法？"
            
            try:
                # Add a message from an agent asking for user's opinion
                self.chat.add_message(asking_agent, prompt_msg, is_human=False)
                self.print_message(asking_agent, prompt_msg)
            except Exception as e:
                pass
            
    def show_history(self, count: int = 10):
        """Show recent conversation history."""
        messages = self.chat.get_recent_messages(count)
        if not messages:
            msg = "還沒有訊息。" if self.language == 'zh' else "No messages yet."
            self.print_system(msg)
            return
        
        msg = f"最後 {len(messages)} 則訊息：" if self.language == 'zh' else f"Last {len(messages)} messages:"
        self.print_system(msg)
        for msg in messages:
            self.print_message(msg.sender, msg.content, msg.is_human)
            
    def get_agent_response(self, agent_name: str):
        """Get response from a specific agent."""
        if agent_name not in self.chat.agents:
            msg = f"找不到代理「{agent_name}」。" if self.language == 'zh' else f"Agent '{agent_name}' not found."
            self.print_system(msg)
            return
            
        try:
            response = self.chat.get_agent_response(agent_name)
            if response:
                self.print_message(agent_name, response)
        except Exception as e:
            msg = f"獲取回應時出錯：{str(e)}" if self.language == 'zh' else f"Error getting response: {str(e)}"
            self.print_system(msg)
            
    def conversation_round(self):
        """Get responses from all agents in sequence."""
        if not self.chat.agents:
            msg = "沒有可用的代理進行對話輪次。" if self.language == 'zh' else "No agents available for conversation round."
            self.print_system(msg)
            return
        
        msg = "開始對話輪次..." if self.language == 'zh' else "Starting conversation round..."
        self.print_system(msg)
        for agent_name in self.chat.agents.keys():
            try:
                response = self.chat.get_agent_response(agent_name)
                if response:
                    self.print_message(agent_name, response)
            except Exception as e:
                msg = f"從 {agent_name} 獲取錯誤：{str(e)}" if self.language == 'zh' else f"Error from {agent_name}: {str(e)}"
                self.print_system(msg)
                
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
                msg = "用法：/add <預設名稱>" if self.language == 'zh' else "Usage: /add <preset_name>"
                self.print_system(msg)
            else:
                self.add_preset_agent(parts[1])
        elif command == "/create":
            if len(parts) < 2:
                msg = "用法：/create <主題> [數量]" if self.language == 'zh' else "Usage: /create <theme> [count]"
                self.print_system(msg)
            else:
                theme = parts[1]
                try:
                    count = int(parts[2]) if len(parts) > 2 else 2
                    self.auto_create_agents(theme, count)
                except ValueError:
                    msg = "錯誤：數量必須是有效的整數" if self.language == 'zh' else "Error: count must be a valid integer"
                    self.print_system(msg)
        elif command == "/custom":
            self.create_custom_agent()
        elif command == "/remove":
            if len(parts) < 2:
                msg = "用法：/remove <代理名稱>" if self.language == 'zh' else "Usage: /remove <agent_name>"
                self.print_system(msg)
            else:
                self.remove_agent(parts[1])
        elif command == "/history":
            try:
                count = int(parts[1]) if len(parts) > 1 else 10
                self.show_history(count)
            except ValueError:
                msg = "錯誤：數量必須是有效的整數" if self.language == 'zh' else "Error: count must be a valid integer"
                self.print_system(msg)
        elif command == "/clear":
            self.chat.clear_history()
            msg = "對話歷史已清除。" if self.language == 'zh' else "Conversation history cleared."
            self.print_system(msg)
        elif command == "/next":
            if len(parts) < 2:
                msg = "用法：/next <代理名稱>" if self.language == 'zh' else "Usage: /next <agent_name>"
                self.print_system(msg)
            else:
                # Handle quoted names
                agent_name = ' '.join(parts[1:]) if len(parts) > 2 else parts[1]
                agent_name = agent_name.strip('"')
                self.get_agent_response(agent_name)
        elif command == "/round":
            self.conversation_round()
        elif command == "/auto":
            if len(parts) > 1 and parts[1].lower() == "off":
                self.auto_mode = False
                msg = "自動對話模式已關閉。" if self.language == 'zh' else "Auto conversation mode disabled."
                self.print_system(msg)
            else:
                self.auto_mode = True
                msg = "自動對話模式已開啟。代理將在您發送訊息後自動開始討論。" if self.language == 'zh' else "Auto conversation mode enabled. Agents will automatically start discussing after you send a message."
                self.print_system(msg)
        elif command == "/language":
            if len(parts) < 2:
                available = ", ".join([f"{code} ({name})" for code, name in LANGUAGES.items()])
                msg = f"用法：/language <代碼>。可用的：{available}" if self.language == 'zh' else f"Usage: /language <code>. Available: {available}"
                self.print_system(msg)
            else:
                self.set_language(parts[1])
        else:
            msg = f"未知指令：{command}。輸入 /help 查看可用指令。" if self.language == 'zh' else f"Unknown command: {command}. Type /help for available commands."
            self.print_system(msg)
            
        return True
        
    def run(self):
        """Run the interactive chat CLI."""
        welcome_msg = "歡迎使用多代理聊天服務！" if self.language == 'zh' else "Welcome to Multi-Agent Chat Service!"
        help_msg = "輸入 /help 查看可用指令。" if self.language == 'zh' else "Type /help for available commands."
        self.print_system(welcome_msg)
        self.print_system(help_msg)
        print()
        
        # Check for API key
        if not os.getenv("OPENAI_API_KEY"):
            warning_msg = "警告：環境變數中找不到 OPENAI_API_KEY。" if self.language == 'zh' else "Warning: OPENAI_API_KEY not found in environment."
            env_msg = "請在 .env 檔案或環境變數中設定。" if self.language == 'zh' else "Please set it in .env file or environment variables."
            self.print_system(warning_msg)
            self.print_system(env_msg)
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
                    self.chat.add_message(self.username, user_input, is_human=True)
                    self.print_message(self.username, user_input, is_human=True)
                    
                    # Extract mentions from user input
                    mentions = self.extract_mentions(user_input)
                    
                    # Handle mentions or auto mode
                    if mentions:
                        # User mentioned specific agents
                        for mention in mentions:
                            if mention in self.chat.agents:
                                self.get_agent_response(mention)
                            elif mention != self.username:
                                msg = f"找不到代理「{mention}」。" if self.language == 'zh' else f"Agent '{mention}' not found."
                                self.print_system(msg)
                        
                        # If auto mode is on, start discussion after mentioned agents respond
                        if self.auto_mode and len(self.chat.agents) > 0:
                            time.sleep(0.5)
                            self.auto_conversation_round(self.auto_rounds, mentions)
                    elif self.auto_mode and len(self.chat.agents) > 0:
                        # Auto mode: agents automatically start discussing
                        time.sleep(0.5)
                        self.auto_conversation_round(self.auto_rounds)
                    
            except KeyboardInterrupt:
                print()
                interrupt_msg = "已中斷。輸入 /quit 退出。" if self.language == 'zh' else "Interrupted. Type /quit to exit."
                self.print_system(interrupt_msg)
            except EOFError:
                break
            except Exception as e:
                msg = f"錯誤：{str(e)}" if self.language == 'zh' else f"Error: {str(e)}"
                self.print_system(msg)
        
        goodbye_msg = "感謝聊天！再見！" if self.language == 'zh' else "Thanks for chatting! Goodbye!"
        self.print_system(goodbye_msg)


@click.command()
@click.option('--quick-start', type=str, help='Quick start with a preset scenario (renaissance, tech_team)')
@click.option('--language', '-l', type=str, default='zh', help='Interface language (en, zh, ja, es, fr)')
@click.option('--auto', is_flag=True, help='Enable auto conversation mode')
def main(quick_start, language, auto):
    """Multi-Agent Chat Service - Interactive CLI for group conversations with AI agents."""
    
    cli = ChatCLI()
    
    # Set language
    if language:
        cli.set_language(language)
    
    # Set auto mode
    if auto:
        cli.auto_mode = True
    
    # Quick start scenarios
    if quick_start:
        if quick_start == "renaissance":
            msg = "載入文藝復興藝術家場景..." if cli.language == 'zh' else "Loading Renaissance Artists scenario..."
            cli.print_system(msg)
            cli.add_preset_agent("davinci")
            cli.add_preset_agent("michelangelo")
            initial_msg = "你們對藝術與科學之間的關係有什麼看法？" if cli.language == 'zh' else "What are your thoughts on the relationship between art and science?"
            cli.chat.add_message("System", initial_msg, is_human=True)
        elif quick_start == "tech_team":
            msg = "載入科技團隊場景..." if cli.language == 'zh' else "Loading Tech Team scenario..."
            cli.print_system(msg)
            cli.add_preset_agent("engineer")
            cli.add_preset_agent("designer")
            cli.add_preset_agent("product_manager")
            initial_msg = "讓我們討論如何改善應用程式的使用者體驗。" if cli.language == 'zh' else "Let's discuss how to improve our app's user experience."
            cli.chat.add_message("System", initial_msg, is_human=True)
        else:
            msg = f"未知的快速開始場景：{quick_start}" if cli.language == 'zh' else f"Unknown quick start: {quick_start}"
            cli.print_system(msg)
    
    cli.run()


if __name__ == "__main__":
    main()
