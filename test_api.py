"""
API 測試腳本
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"


def print_response(title, response):
    """美化輸出回應"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"狀態碼: {response.status_code}")
    try:
        print(f"回應內容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(f"回應內容: {response.text}")
    print()


def test_agent_api():
    """測試 Agent API"""
    print("\n" + "="*60)
    print("開始測試 Agent API")
    print("="*60)
    
    # 1. 創建 Agent
    print("\n1. 創建 Agent (agent_001)")
    agent_data = {
        "uid": "agent_001",
        "name": "Leonardo da Vinci",
        "system_prompt": "You are Leonardo da Vinci, a Renaissance artist and inventor."
    }
    response = requests.post(f"{BASE_URL}/agents", json=agent_data)
    print_response("創建 Agent", response)
    
    # 2. 取得所有 Agents
    print("\n2. 取得所有 Agents")
    response = requests.get(f"{BASE_URL}/agents")
    print_response("取得所有 Agents", response)
    
    # 3. 取得單一 Agent
    print("\n3. 取得單一 Agent (agent_001)")
    response = requests.get(f"{BASE_URL}/agents/agent_001")
    print_response("取得單一 Agent", response)
    
    # 4. 更新 Agent
    print("\n4. 更新 Agent (agent_001)")
    update_data = {
        "name": "Leonardo da Vinci (Updated)",
        "system_prompt": "You are Leonardo da Vinci, updated system prompt."
    }
    response = requests.put(f"{BASE_URL}/agents/agent_001", json=update_data)
    print_response("更新 Agent", response)
    
    # 5. 再次取得更新後的 Agent
    print("\n5. 確認更新後的 Agent")
    response = requests.get(f"{BASE_URL}/agents/agent_001")
    print_response("取得更新後的 Agent", response)
    
    # 6. 刪除 Agent (可選)
    # print("\n6. 刪除 Agent (agent_001)")
    # response = requests.delete(f"{BASE_URL}/agents/agent_001")
    # print_response("刪除 Agent", response)


def test_user_api():
    """測試 User API"""
    print("\n" + "="*60)
    print("開始測試 User API")
    print("="*60)
    
    # 1. 創建 User
    print("\n1. 創建 User (user_001)")
    user_data = {
        "uid": "user_001",
        "name": "John Doe",
        "preference": {
            "language": "zh-TW",
            "theme": "dark",
            "notifications": True
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    print_response("創建 User", response)
    
    # 2. 取得所有 Users
    print("\n2. 取得所有 Users")
    response = requests.get(f"{BASE_URL}/users")
    print_response("取得所有 Users", response)
    
    # 3. 取得單一 User
    print("\n3. 取得單一 User (user_001)")
    response = requests.get(f"{BASE_URL}/users/user_001")
    print_response("取得單一 User", response)
    
    # 4. 更新 User
    print("\n4. 更新 User (user_001)")
    update_data = {
        "name": "John Doe (Updated)",
        "preference": {
            "language": "en-US",
            "theme": "light",
            "notifications": False
        }
    }
    response = requests.put(f"{BASE_URL}/users/user_001", json=update_data)
    print_response("更新 User", response)


def test_chat_api():
    """測試 Chat API"""
    print("\n" + "="*60)
    print("開始測試 Chat API")
    print("="*60)
    
    # 1. 創建 Chat
    print("\n1. 創建 Chat (chat_001)")
    chat_data = {
        "uid": "chat_001",
        "content": "Hello, how are you?",
        "created_by": "user_001"
    }
    response = requests.post(f"{BASE_URL}/chats", json=chat_data)
    print_response("創建 Chat", response)
    
    # 2. 創建另一個 Chat (由 agent 創建)
    print("\n2. 創建 Chat (chat_002) - 由 agent 創建")
    chat_data2 = {
        "uid": "chat_002",
        "content": "I am doing well, thank you!",
        "created_by": "agent_001"
    }
    response = requests.post(f"{BASE_URL}/chats", json=chat_data2)
    print_response("創建 Chat (agent)", response)
    
    # 3. 取得所有 Chats
    print("\n3. 取得所有 Chats")
    response = requests.get(f"{BASE_URL}/chats")
    print_response("取得所有 Chats", response)
    
    # 4. 取得特定 user 的 Chats
    print("\n4. 取得特定 user 的 Chats (created_by=user_001)")
    response = requests.get(f"{BASE_URL}/chats?created_by=user_001")
    print_response("取得特定 user 的 Chats", response)
    
    # 5. 取得單一 Chat
    print("\n5. 取得單一 Chat (chat_001)")
    response = requests.get(f"{BASE_URL}/chats/chat_001")
    print_response("取得單一 Chat", response)
    
    # 6. 更新 Chat
    print("\n6. 更新 Chat (chat_001)")
    update_data = {
        "content": "Hello, how are you? (Updated message)"
    }
    response = requests.put(f"{BASE_URL}/chats/chat_001", json=update_data)
    print_response("更新 Chat", response)


def test_health_check():
    """測試健康檢查"""
    print("\n" + "="*60)
    print("測試健康檢查")
    print("="*60)
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_response("健康檢查", response)
    except Exception as e:
        print(f"無法連接到 API: {e}")
        print("請確認 API 伺服器已啟動 (python mongo_api/run.py)")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("ElevenLabs API 測試腳本")
    print("="*60)
    print("\n請確認 API 伺服器已啟動:")
    print("  python mongo_api/run.py")
    print("\n或")
    print("  uvicorn mongo_api.main:app --reload")
    
    input("\n按 Enter 開始測試...")
    
    try:
        # 測試健康檢查
        test_health_check()
        
        # 測試 Agent API
        test_agent_api()
        
        # 測試 User API
        test_user_api()
        
        # 測試 Chat API
        test_chat_api()
        
        print("\n" + "="*60)
        print("所有測試完成！")
        print("="*60)
        
    except requests.exceptions.ConnectionError:
        print("\n錯誤: 無法連接到 API 伺服器")
        print("請確認:")
        print("1. API 伺服器已啟動 (python mongo_api/run.py)")
        print("2. 伺服器運行在 http://localhost:8000")
    except Exception as e:
        print(f"\n發生錯誤: {e}")
        import traceback
        traceback.print_exc()

