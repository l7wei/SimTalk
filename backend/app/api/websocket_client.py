"""
WebSocket Client Example for Multi-Agent Chat API
Demonstrates real-time chat functionality
"""

import asyncio
import websockets
import json
from datetime import datetime


async def chat_client(session_id="websocket-demo"):
    """Connect to the WebSocket endpoint and chat with agents."""
    uri = f"ws://localhost:8000/ws/{session_id}"
    
    print("="*60)
    print("Multi-Agent Chat - WebSocket Client")
    print("="*60)
    print(f"Connecting to: {uri}")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected to Multi-Agent Chat!")
            print("\nCommands:")
            print("  - Type your message to chat with agents")
            print("  - Use @agent_name to mention specific agents")
            print("  - Type '/agents' to list active agents")
            print("  - Type '/clear' to clear conversation history")
            print("  - Type '/quit' to exit")
            print("="*60 + "\n")
            
            # Create a task to receive messages
            async def receive_messages():
                try:
                    while True:
                        message = await websocket.recv()
                        data = json.loads(message)
                        
                        msg_type = data.get("type", "unknown")
                        sender = data.get("sender", "System")
                        content = data.get("content", "")
                        timestamp = data.get("timestamp", "")
                        
                        # Format timestamp
                        try:
                            dt = datetime.fromisoformat(timestamp)
                            time_str = dt.strftime("%H:%M:%S")
                        except:
                            time_str = ""
                        
                        # Display message based on type
                        if msg_type == "user_message":
                            print(f"[{time_str}] 💬 {sender}: {content}")
                        elif msg_type == "agent_response":
                            print(f"[{time_str}] 🤖 {sender}: {content}")
                        elif msg_type == "system":
                            print(f"[{time_str}] ℹ️  System: {content}")
                        elif msg_type == "error":
                            print(f"[{time_str}] ❌ Error: {content}")
                        else:
                            print(f"[{time_str}] {sender}: {content}")
                        
                except websockets.exceptions.ConnectionClosed:
                    print("\n❌ Connection closed by server")
                except Exception as e:
                    print(f"\n❌ Error receiving message: {e}")
            
            # Start receiving messages in background
            receive_task = asyncio.create_task(receive_messages())
            
            # Send messages
            try:
                while True:
                    # Get user input
                    user_input = await asyncio.get_event_loop().run_in_executor(
                        None, input, "You: "
                    )
                    
                    if user_input.strip() == "/quit":
                        print("Goodbye!")
                        break
                    
                    if not user_input.strip():
                        continue
                    
                    # Prepare message
                    if user_input.startswith("/"):
                        # Command
                        message = {
                            "type": "command",
                            "content": user_input
                        }
                    else:
                        # Regular message
                        # Extract mentions (simple implementation)
                        mentioned = []
                        if "@" in user_input:
                            # Simple mention extraction
                            words = user_input.split()
                            for word in words:
                                if word.startswith("@"):
                                    mentioned.append(word[1:])
                        
                        message = {
                            "type": "message",
                            "sender": "User",
                            "content": user_input,
                            "mentioned_agents": mentioned
                        }
                    
                    # Send message
                    await websocket.send(json.dumps(message))
                    
            except KeyboardInterrupt:
                print("\nInterrupted by user")
            except Exception as e:
                print(f"\n❌ Error: {e}")
            finally:
                receive_task.cancel()
                
    except ConnectionRefusedError:
        print("❌ Error: Cannot connect to WebSocket server")
        print("   Make sure the API server is running: python api/run.py")
    except Exception as e:
        print(f"❌ Error: {e}")


async def demo_conversation():
    """Run a demo conversation with predefined messages."""
    session_id = "demo-session"
    uri = f"ws://localhost:8000/ws/{session_id}"
    
    print("="*60)
    print("Demo: Automated Conversation")
    print("="*60)
    
    # First, create some agents using REST API
    import requests
    BASE_URL = "http://localhost:8000"
    
    print("\n1️⃣  Creating agents...")
    
    # Create Leonardo da Vinci
    response = requests.post(
        f"{BASE_URL}/agents/preset",
        params={"session_id": session_id},
        json={"preset_name": "davinci", "language": "zh"}
    )
    if response.status_code == 200:
        print("   ✅ Created Leonardo da Vinci")
    
    # Create Michelangelo
    response = requests.post(
        f"{BASE_URL}/agents/preset",
        params={"session_id": session_id},
        json={"preset_name": "michelangelo", "language": "zh"}
    )
    if response.status_code == 200:
        print("   ✅ Created Michelangelo")
    
    # Now connect via WebSocket
    print("\n2️⃣  Connecting to WebSocket...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("   ✅ Connected!\n")
            
            # Receive messages task
            async def receive():
                while True:
                    try:
                        message = await websocket.recv()
                        data = json.loads(message)
                        
                        sender = data.get("sender", "System")
                        content = data.get("content", "")
                        msg_type = data.get("type", "")
                        
                        if msg_type == "user_message":
                            print(f"💬 {sender}: {content}\n")
                        elif msg_type == "agent_response":
                            print(f"🤖 {sender}:")
                            print(f"   {content}\n")
                        elif msg_type == "system":
                            print(f"ℹ️  {content}\n")
                    except:
                        break
            
            receive_task = asyncio.create_task(receive())
            
            # Send demo messages
            print("3️⃣  Starting conversation...\n")
            print("-" * 60 + "\n")
            
            # Message 1
            await websocket.send(json.dumps({
                "type": "message",
                "sender": "User",
                "content": "你們對藝術創作中最重要的元素是什麼？",
                "mentioned_agents": []
            }))
            await asyncio.sleep(8)  # Wait for responses
            
            # Message 2
            await websocket.send(json.dumps({
                "type": "message",
                "sender": "User",
                "content": "@Leonardo @Michelangelo 你們同意彼此的觀點嗎？",
                "mentioned_agents": ["Leonardo da Vinci", "Michelangelo"]
            }))
            await asyncio.sleep(8)
            
            print("-" * 60)
            print("\n✅ Demo completed!")
            
            receive_task.cancel()
            
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main entry point."""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        # Run automated demo
        asyncio.run(demo_conversation())
    else:
        # Run interactive client
        asyncio.run(chat_client())


if __name__ == "__main__":
    main()
