#!/usr/bin/env python3
"""
Tests for the API service layer.
Tests business logic without requiring OpenAI API key.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from api.services import ChatSessionManager, AgentService, ChatService
from core import AgentPersonality, PREDEFINED_PERSONALITIES


def test_session_manager():
    """Test ChatSessionManager functionality."""
    print("Testing ChatSessionManager...")
    
    manager = ChatSessionManager()
    
    # Test session creation
    session1 = manager.create_session("Test Session 1", "en")
    assert session1.name == "Test Session 1"
    assert session1.language == "en"
    assert session1.active == True
    print("  ✓ Session creation works")
    
    # Test session retrieval
    retrieved = manager.get_session(session1.session_id)
    assert retrieved is not None
    assert retrieved.name == "Test Session 1"
    print("  ✓ Session retrieval works")
    
    # Test session metadata
    metadata = manager.get_session_metadata(session1.session_id)
    assert metadata is not None
    assert metadata.session_id == session1.session_id
    print("  ✓ Session metadata retrieval works")
    
    # Test multiple sessions
    session2 = manager.create_session("Test Session 2", "zh")
    sessions = manager.list_sessions()
    assert len(sessions) == 2
    print("  ✓ Multiple sessions work")
    
    # Test session deletion
    success = manager.delete_session(session1.session_id)
    assert success == True
    assert manager.get_session(session1.session_id) is None
    print("  ✓ Session deletion works")
    
    print("✓ ChatSessionManager works correctly\n")


def test_agent_service():
    """Test AgentService functionality."""
    print("Testing AgentService...")
    
    manager = ChatSessionManager()
    session = manager.create_session("Agent Test Session", "en")
    agent_service = AgentService(manager)
    
    # Test listing empty agents
    agents = agent_service.list_agents_in_session(session.session_id)
    assert len(agents) == 0
    print("  ✓ Empty agent list works")
    
    # Test adding custom agent (without requiring API key)
    personality = AgentPersonality(
        name="Test Agent",
        role="Test Role",
        personality_traits="test, traits",
        speaking_style="test style",
        background="test background"
    )
    agent = agent_service.add_agent_to_session(session.session_id, personality)
    assert agent is not None
    assert agent.name == "Test Agent"
    print("  ✓ Custom agent addition works")
    
    # Test listing agents after addition
    agents = agent_service.list_agents_in_session(session.session_id)
    assert len(agents) == 1
    assert agents[0]["name"] == "Test Agent"
    print("  ✓ Agent listing works")
    
    # Test adding preset agent
    preset_agent = agent_service.add_preset_agent(session.session_id, "davinci")
    assert preset_agent is not None
    assert preset_agent.name == "Leonardo da Vinci"
    print("  ✓ Preset agent addition works")
    
    # Test agent removal
    success = agent_service.remove_agent_from_session(session.session_id, "Test Agent")
    assert success == True
    agents = agent_service.list_agents_in_session(session.session_id)
    assert len(agents) == 1  # Only Leonardo da Vinci remains
    print("  ✓ Agent removal works")
    
    # Test invalid preset
    invalid_agent = agent_service.add_preset_agent(session.session_id, "invalid_preset")
    assert invalid_agent is None
    print("  ✓ Invalid preset handling works")
    
    # Test invalid session
    agents = agent_service.list_agents_in_session("invalid-session-id")
    assert len(agents) == 0
    print("  ✓ Invalid session handling works")
    
    print("✓ AgentService works correctly\n")


def test_chat_service():
    """Test ChatService functionality."""
    print("Testing ChatService...")
    
    manager = ChatSessionManager()
    session = manager.create_session("Chat Test Session", "en")
    chat_service = ChatService(manager)
    
    # Test sending message
    message = chat_service.send_message(session.session_id, "User", "Hello!", True)
    assert message is not None
    assert message.sender == "User"
    assert message.content == "Hello!"
    assert message.is_human == True
    print("  ✓ Message sending works")
    
    # Test getting history
    history = chat_service.get_conversation_history(session.session_id)
    assert len(history) == 1
    assert history[0]["sender"] == "User"
    assert history[0]["content"] == "Hello!"
    print("  ✓ History retrieval works")
    
    # Test history with count
    chat_service.send_message(session.session_id, "User", "Message 2")
    chat_service.send_message(session.session_id, "User", "Message 3")
    history = chat_service.get_conversation_history(session.session_id, count=2)
    assert len(history) == 2
    print("  ✓ History with count works")
    
    # Test clearing history
    success = chat_service.clear_history(session.session_id)
    assert success == True
    history = chat_service.get_conversation_history(session.session_id)
    assert len(history) == 0
    print("  ✓ History clearing works")
    
    # Test invalid session
    message = chat_service.send_message("invalid-session", "User", "Test")
    assert message is None
    print("  ✓ Invalid session handling works")
    
    print("✓ ChatService works correctly\n")


def test_integration():
    """Test integration of all services."""
    print("Testing service integration...")
    
    # Create session
    manager = ChatSessionManager()
    session = manager.create_session("Integration Test", "zh")
    
    # Initialize services
    agent_service = AgentService(manager)
    chat_service = ChatService(manager)
    
    # Add multiple agents
    agent_service.add_preset_agent(session.session_id, "engineer")
    agent_service.add_preset_agent(session.session_id, "designer")
    
    agents = agent_service.list_agents_in_session(session.session_id)
    assert len(agents) == 2
    print("  ✓ Multiple agents added")
    
    # Send messages
    chat_service.send_message(session.session_id, "User", "Let's discuss UX")
    history = chat_service.get_conversation_history(session.session_id)
    assert len(history) == 1
    print("  ✓ Messages sent")
    
    # Note: We can't test agent responses without API key
    # But the structure is ready for it
    
    print("✓ Service integration works correctly\n")


def test_preset_personalities():
    """Test that all preset personalities are valid."""
    print("Testing preset personalities...")
    
    count = len(PREDEFINED_PERSONALITIES)
    print(f"  Found {count} preset personalities")
    
    for key, personality in PREDEFINED_PERSONALITIES.items():
        assert personality.name is not None
        assert personality.role is not None
        assert personality.personality_traits is not None
        assert personality.speaking_style is not None
        print(f"  ✓ {key}: {personality.name}")
    
    print(f"✓ All {count} preset personalities are valid\n")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Running API Service Tests")
    print("=" * 60)
    print()
    
    passed = 0
    failed = 0
    
    tests = [
        test_session_manager,
        test_agent_service,
        test_chat_service,
        test_integration,
        test_preset_personalities,
    ]
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
