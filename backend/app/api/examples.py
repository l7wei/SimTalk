"""
Example usage of the Multi-Agent Chat API
Demonstrates various API endpoints and features
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8000"
SESSION_ID = "example-session"


def print_response(title, response):
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(response.text)
    print()


def example_1_create_preset_agents():
    """Example 1: Create agents from presets."""
    print("\n" + "="*60)
    print("Example 1: Creating Agents from Presets")
    print("="*60)
    
    # List available presets
    response = requests.get(f"{BASE_URL}/agents/presets/list")
    print_response("Available Presets", response)
    
    # Create Leonardo da Vinci
    response = requests.post(
        f"{BASE_URL}/agents/preset",
        params={"session_id": SESSION_ID},
        json={
            "preset_name": "davinci",
            "language": "zh"
        }
    )
    print_response("Created Leonardo da Vinci", response)
    
    # Create Michelangelo
    response = requests.post(
        f"{BASE_URL}/agents/preset",
        params={"session_id": SESSION_ID},
        json={
            "preset_name": "michelangelo",
            "language": "zh"
        }
    )
    print_response("Created Michelangelo", response)
    
    # List all agents
    response = requests.get(
        f"{BASE_URL}/agents",
        params={"session_id": SESSION_ID}
    )
    print_response("All Agents in Session", response)


def example_2_custom_agent():
    """Example 2: Create a custom agent."""
    print("\n" + "="*60)
    print("Example 2: Creating Custom Agent")
    print("="*60)
    
    response = requests.post(
        f"{BASE_URL}/agents/custom",
        params={"session_id": SESSION_ID},
        json={
            "name": "愛因斯坦",
            "role": "理論物理學家",
            "personality_traits": "好奇、富有想像力、深思熟慮",
            "speaking_style": "使用思想實驗和類比來解釋概念",
            "background": "提出相對論，徹底改變了我們對時間和空間的理解",
            "language": "zh"
        }
    )
    print_response("Created Custom Agent: Einstein", response)


def example_3_theme_based_agents():
    """Example 3: Auto-create agents based on theme."""
    print("\n" + "="*60)
    print("Example 3: Theme-Based Agent Creation")
    print("="*60)
    
    response = requests.post(
        f"{BASE_URL}/agents/theme",
        params={"session_id": "theme-session"},
        json={
            "theme": "古希臘哲學家",
            "count": 3,
            "language": "zh"
        }
    )
    print_response("Created Greek Philosophers", response)


def example_4_conversation():
    """Example 4: Have a conversation with agents."""
    print("\n" + "="*60)
    print("Example 4: Conversation with Agents")
    print("="*60)
    
    # Add user message
    response = requests.post(
        f"{BASE_URL}/messages",
        params={"session_id": SESSION_ID},
        json={
            "sender": "User",
            "content": "你們對藝術與科學之間的關係有什麼看法？",
            "is_human": True
        }
    )
    print_response("User Message Added", response)
    
    # Get response from Leonardo da Vinci
    response = requests.post(
        f"{BASE_URL}/agents/Leonardo da Vinci/respond",
        params={"session_id": SESSION_ID}
    )
    print_response("Leonardo da Vinci's Response", response)
    
    # Get response from Michelangelo
    response = requests.post(
        f"{BASE_URL}/agents/Michelangelo/respond",
        params={"session_id": SESSION_ID}
    )
    print_response("Michelangelo's Response", response)


def example_5_conversation_round():
    """Example 5: Run a conversation round."""
    print("\n" + "="*60)
    print("Example 5: Conversation Round")
    print("="*60)
    
    # Add a new topic
    response = requests.post(
        f"{BASE_URL}/messages",
        params={"session_id": SESSION_ID},
        json={
            "sender": "User",
            "content": "創意從何而來？",
            "is_human": True
        }
    )
    print_response("New Topic Added", response)
    
    # Run conversation round
    response = requests.post(
        f"{BASE_URL}/conversation/round",
        params={"session_id": SESSION_ID},
        json={
            "rounds": 1
        }
    )
    print_response("Conversation Round Results", response)


def example_6_auto_conversation():
    """Example 6: Auto conversation mode."""
    print("\n" + "="*60)
    print("Example 6: Auto Conversation Mode")
    print("="*60)
    
    # Start auto conversation
    response = requests.post(
        f"{BASE_URL}/conversation/auto",
        params={"session_id": SESSION_ID},
        json={
            "rounds": 2,
            "username": "User"
        }
    )
    print_response("Auto Conversation Results", response)


def example_7_message_history():
    """Example 7: Get conversation history."""
    print("\n" + "="*60)
    print("Example 7: Conversation History")
    print("="*60)
    
    response = requests.get(
        f"{BASE_URL}/messages",
        params={"session_id": SESSION_ID, "limit": 20}
    )
    print_response("Last 20 Messages", response)


def example_8_language_switching():
    """Example 8: Switch language."""
    print("\n" + "="*60)
    print("Example 8: Language Switching")
    print("="*60)
    
    # Switch to English
    response = requests.post(
        f"{BASE_URL}/language",
        params={"session_id": SESSION_ID},
        json={
            "language": "en"
        }
    )
    print_response("Switched to English", response)
    
    # Ask a question in English
    response = requests.post(
        f"{BASE_URL}/messages",
        params={"session_id": SESSION_ID},
        json={
            "sender": "User",
            "content": "What is the relationship between art and mathematics?",
            "is_human": True
        }
    )
    print_response("English Question Added", response)
    
    # Get response
    response = requests.post(
        f"{BASE_URL}/agents/Leonardo da Vinci/respond",
        params={"session_id": SESSION_ID}
    )
    print_response("Leonardo's English Response", response)


def example_9_session_management():
    """Example 9: Session management."""
    print("\n" + "="*60)
    print("Example 9: Session Management")
    print("="*60)
    
    # Get session info
    response = requests.get(f"{BASE_URL}/sessions/{SESSION_ID}")
    print_response("Session Information", response)
    
    # Create a new session
    response = requests.post(
        f"{BASE_URL}/sessions",
        params={"session_id": "new-session"},
        json={
            "name": "New Chat Session",
            "language": "en"
        }
    )
    print_response("New Session Created", response)


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("Multi-Agent Chat API Examples")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    print(f"Session ID: {SESSION_ID}")
    
    # Check API health
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_response("API Health Check", response)
    except Exception as e:
        print(f"\n❌ Error: Cannot connect to API at {BASE_URL}")
        print(f"   Make sure the API server is running.")
        print(f"   Start it with: python api/run.py")
        return
    
    # Run examples
    try:
        example_1_create_preset_agents()
        time.sleep(1)
        
        example_2_custom_agent()
        time.sleep(1)
        
        example_4_conversation()
        time.sleep(1)
        
        example_5_conversation_round()
        time.sleep(1)
        
        example_6_auto_conversation()
        time.sleep(1)
        
        example_7_message_history()
        time.sleep(1)
        
        example_8_language_switching()
        time.sleep(1)
        
        example_9_session_management()
        
        # Optional: Run theme-based creation (requires API calls)
        # example_3_theme_based_agents()
        
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("Examples completed!")
    print("="*60)
    print("\nNext steps:")
    print("1. Explore the API documentation at http://localhost:8000/docs")
    print("2. Try the WebSocket example with examples/websocket_client.py")
    print("3. Build your own frontend application!")


if __name__ == "__main__":
    main()
