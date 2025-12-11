#!/usr/bin/env python3
"""
Test script for new CLI features
"""

import sys
import os

# Add the parent directory to the path to access core module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def test_imports():
    """Test that all modules import correctly."""
    print("Testing imports...")
    try:
        from cli.chat_cli import ChatCLI
        from core import Agent, AgentPersonality, GroupChat, AgentCreator, LANGUAGES
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        return False

def test_mention_extraction():
    """Test @ mention extraction."""
    print("\nTesting mention extraction...")
    from cli.chat_cli import ChatCLI
    
    cli = ChatCLI()
    
    # Test single mention
    mentions = cli.extract_mentions("@davinci what do you think?")
    assert "davinci" in mentions, "Failed to extract single mention"
    print("✓ Single mention extraction works")
    
    # Test quoted mention
    mentions = cli.extract_mentions('@"Leonardo da Vinci" your thoughts?')
    assert "Leonardo da Vinci" in mentions, "Failed to extract quoted mention"
    print("✓ Quoted mention extraction works")
    
    # Test multiple mentions
    mentions = cli.extract_mentions("@davinci and @michelangelo what do you both think?")
    assert "davinci" in mentions and "michelangelo" in mentions, "Failed to extract multiple mentions"
    print("✓ Multiple mention extraction works")
    
    return True

def test_language_support():
    """Test language support."""
    print("\nTesting language support...")
    from chat_cli import ChatCLI, LANGUAGES
    
    cli = ChatCLI()
    
    # Test language setting for all supported languages
    for lang_code in LANGUAGES.keys():
        cli.set_language(lang_code)
        assert cli.language == lang_code, f"Failed to set language to {lang_code}"
    
    print(f"✓ Language support works for all {len(LANGUAGES)} languages")
    return True

def test_agent_language():
    """Test agent language setting."""
    print("\nTesting agent language setting...")
    
    # Skip if no API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⊘ Skipped (requires OPENAI_API_KEY)")
        return True
    
    from multi_agent_chat import Agent, AgentPersonality
    
    personality = AgentPersonality(
        name="Test Agent",
        role="Tester",
        personality_traits="curious, methodical",
        speaking_style="Clear and concise"
    )
    
    agent = Agent(personality)
    
    # Test setting different languages
    for lang in ['en', 'zh', 'ja']:
        agent.set_language(lang)
        assert lang in agent.system_prompt or 'language' in agent.system_prompt.lower(), \
            f"Language instruction not found in system prompt for {lang}"
    
    print("✓ Agent language setting works")
    return True

def test_cli_initialization():
    """Test CLI initialization."""
    print("\nTesting CLI initialization...")
    from chat_cli import ChatCLI
    from multi_agent_chat import DEFAULT_LANGUAGE
    
    cli = ChatCLI()
    
    assert not cli.auto_mode, "Auto mode should be disabled by default"
    assert cli.language == DEFAULT_LANGUAGE, f"Default language should be {DEFAULT_LANGUAGE}"
    assert cli.auto_rounds == 3, "Default auto rounds should be 3"
    
    print("✓ CLI initialization works correctly")
    return True

def test_group_chat():
    """Test group chat basic functionality."""
    print("\nTesting group chat...")
    
    # Skip if no API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⊘ Skipped (requires OPENAI_API_KEY)")
        return True
    
    from multi_agent_chat import GroupChat, Agent, AgentPersonality
    
    chat = GroupChat("Test Chat")
    
    # Create and add an agent
    personality = AgentPersonality(
        name="Test Agent",
        role="Tester",
        personality_traits="helpful",
        speaking_style="friendly"
    )
    agent = Agent(personality)
    chat.add_agent(agent)
    
    assert "Test Agent" in chat.agents, "Agent not added to chat"
    
    # Add a message
    chat.add_message("User", "Hello", is_human=True)
    assert len(chat.conversation_history) == 1, "Message not added to history"
    
    # Test message retrieval
    recent = chat.get_recent_messages(1)
    assert len(recent) == 1, "Failed to retrieve recent messages"
    assert recent[0].content == "Hello", "Message content mismatch"
    
    print("✓ Group chat basic functionality works")
    return True

def main():
    """Run all tests."""
    print("=" * 60)
    print("Running tests for new CLI features")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_mention_extraction,
        test_language_support,
        test_agent_language,
        test_cli_initialization,
        test_group_chat,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
