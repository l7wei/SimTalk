#!/usr/bin/env python3
"""
Basic tests for the multi-agent chat service.
Tests core functionality without requiring API calls.
"""

import sys
import os

# Add parent directory to path to import from core
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core import (
    AgentPersonality, ChatMessage, GroupChat, 
    create_agent_from_preset, PREDEFINED_PERSONALITIES
)


def test_agent_personality():
    """Test AgentPersonality creation."""
    print("Testing AgentPersonality...")
    
    personality = AgentPersonality(
        name="Test Agent",
        role="Tester",
        personality_traits="curious, analytical",
        speaking_style="Direct and clear"
    )
    
    assert personality.name == "Test Agent"
    assert personality.role == "Tester"
    
    system_prompt = personality.get_system_prompt()
    assert "Test Agent" in system_prompt
    assert "Tester" in system_prompt
    
    print("✓ AgentPersonality works correctly")


def test_chat_message():
    """Test ChatMessage creation."""
    print("Testing ChatMessage...")
    
    msg = ChatMessage(sender="Alice", content="Hello!", is_human=True)
    
    assert msg.sender == "Alice"
    assert msg.content == "Hello!"
    assert msg.is_human == True
    
    formatted = msg.format()
    assert "Alice" in formatted
    assert "Hello!" in formatted
    
    print("✓ ChatMessage works correctly")


def test_group_chat():
    """Test GroupChat functionality."""
    print("Testing GroupChat...")
    
    chat = GroupChat("Test Chat")
    
    assert chat.name == "Test Chat"
    assert len(chat.agents) == 0
    assert len(chat.conversation_history) == 0
    
    # Add message
    msg = chat.add_message("User", "Test message", is_human=True)
    assert len(chat.conversation_history) == 1
    assert msg.sender == "User"
    
    # Get recent messages
    recent = chat.get_recent_messages(1)
    assert len(recent) == 1
    assert recent[0].content == "Test message"
    
    # Clear history
    chat.clear_history()
    assert len(chat.conversation_history) == 0
    
    print("✓ GroupChat works correctly")


def test_predefined_personalities():
    """Test that all predefined personalities are valid."""
    print("Testing predefined personalities...")
    
    expected_presets = ["davinci", "michelangelo", "engineer", "designer", "product_manager"]
    
    for preset in expected_presets:
        assert preset in PREDEFINED_PERSONALITIES, f"Missing preset: {preset}"
        personality = PREDEFINED_PERSONALITIES[preset]
        assert personality.name, f"Preset {preset} has no name"
        assert personality.role, f"Preset {preset} has no role"
        assert personality.personality_traits, f"Preset {preset} has no personality traits"
        assert personality.speaking_style, f"Preset {preset} has no speaking style"
    
    print(f"✓ All {len(expected_presets)} predefined personalities are valid")


def test_agent_creation_from_preset():
    """Test creating agents from presets (without API calls)."""
    print("Testing agent creation from presets...")
    
    # Test that presets exist and can be used to create agents
    # Note: This test may fail if OPENAI_API_KEY is not set, which is OK for basic structure tests
    try:
        for preset_name in ["davinci", "michelangelo", "engineer"]:
            agent = create_agent_from_preset(preset_name)
            assert agent is not None, f"Failed to create agent from preset: {preset_name}"
            assert agent.name, f"Agent from preset {preset_name} has no name"
            assert agent.personality, f"Agent from preset {preset_name} has no personality"
        
        # Test invalid preset
        invalid_agent = create_agent_from_preset("invalid_preset")
        assert invalid_agent is None, "Should return None for invalid preset"
        
        print("✓ Agent creation from presets works correctly")
    except Exception as e:
        if "api_key" in str(e).lower():
            print("⚠ Agent creation skipped (OPENAI_API_KEY not set - this is OK for basic tests)")
        else:
            raise


def run_all_tests():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("Running Multi-Agent Chat Service Tests")
    print("=" * 60 + "\n")
    
    tests = [
        test_agent_personality,
        test_chat_message,
        test_group_chat,
        test_predefined_personalities,
        test_agent_creation_from_preset,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ Test failed: {test.__name__}")
            print(f"  Error: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"✗ Test error: {test.__name__}")
            print(f"  Error: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
