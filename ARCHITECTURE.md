# Multi-Agent Chat Service - Architecture Guide

## 專案架構概覽

本專案採用清晰的分層架構，將核心業務邏輯、用戶界面和API接口完全分離，便於維護和擴展。

```
hackthon/
├── core/                   # 核心業務邏輯層
│   ├── __init__.py
│   ├── models.py          # 領域模型 (Agent, GroupChat等)
│   ├── services.py        # 業務服務 (AgentService, ChatService等)
│   └── schemas.py         # API數據模型 (Pydantic schemas)
│
├── cli/                    # 命令行界面層
│   ├── chat_cli.py        # CLI主程序
│   ├── multi_agent_chat.py # 舊版模型（已廢棄，保留兼容）
│   └── examples.py        # CLI使用範例
│
├── api/                    # FastAPI REST/WebSocket接口層
│   ├── main.py            # FastAPI應用主程序
│   ├── run.py             # API服務器啟動腳本
│   ├── persistence.py     # MongoDB持久化集成
│   ├── examples.py        # REST API使用範例
│   └── websocket_client.py # WebSocket客戶端範例
│
├── mongo_api/             # MongoDB CRUD API（獨立服務）
│   ├── main.py            # MongoDB API主程序
│   ├── models.py          # MongoDB數據模型
│   ├── database.py        # 數據庫連接
│   └── *_api.py          # 各類資源API路由
│
└── docs/
    ├── API_DOCUMENTATION.md  # API完整文檔
    ├── README.md          # 項目說明
    └── ARCHITECTURE.md    # 本文檔
```

## 架構設計原則

### 1. 分層架構 (Layered Architecture)

```
┌─────────────────────────────────────────┐
│   界面層 (Presentation Layer)           │
│   - CLI (chat_cli.py)                   │
│   - FastAPI Endpoints (api/main.py)     │
│   - WebSocket Handler                   │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│   服務層 (Service Layer)                │
│   - AgentService                        │
│   - ChatService                         │
│   - ConversationService                 │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│   領域層 (Domain Layer)                 │
│   - Agent                               │
│   - GroupChat                           │
│   - AgentPersonality                    │
│   - ChatMessage                         │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│   基礎設施層 (Infrastructure Layer)      │
│   - LangChain/OpenAI                    │
│   - MongoDB (Optional)                  │
└─────────────────────────────────────────┘
```

### 2. 依賴倒置 (Dependency Inversion)

- **高層模塊不依賴低層模塊**：CLI和API都依賴核心服務層，而非直接操作模型
- **抽象不依賴細節**：核心業務邏輯不知道它被CLI還是API調用
- **易於測試**：可以輕鬆mock服務層進行單元測試

### 3. 單一職責 (Single Responsibility)

每個模塊都有明確的職責：

- **core/models.py**: 定義業務實體和規則
- **core/services.py**: 實現業務邏輯和操作
- **core/schemas.py**: 定義API數據結構
- **cli/chat_cli.py**: 處理命令行交互
- **api/main.py**: 處理HTTP/WebSocket請求

## 核心組件說明

### Core Layer (核心層)

#### models.py - 領域模型

```python
# 主要類別
- AgentPersonality: Agent的個性定義
- Agent: AI代理實體
- ChatMessage: 對話消息
- GroupChat: 群組對話管理器
- AgentCreator: AI生成新Agent
```

**設計特點**:
- 純業務邏輯，不依賴外部框架
- 使用dataclass簡化數據結構
- 包含預定義的Agent個性庫

#### services.py - 業務服務

```python
# 主要服務
- AgentService: Agent的創建和管理
- ChatService: 對話和消息管理
- ConversationService: 對話流程控制
```

**設計特點**:
- 封裝複雜的業務邏輯
- 提供高級API給上層調用
- 統一錯誤處理

#### schemas.py - API數據模型

```python
# 請求/響應模型
- AgentCreateRequest
- MessageResponse
- ConversationRoundResponse
等等...
```

**設計特點**:
- 使用Pydantic進行數據驗證
- 清晰的輸入輸出定義
- 自動生成API文檔

### CLI Layer (命令行層)

#### chat_cli.py - 命令行界面

**職責**:
- 處理用戶輸入
- 調用核心服務
- 格式化輸出顯示
- 提供互動式體驗

**主要功能**:
- Agent管理 (/add, /create, /remove等)
- 對話控制 (/round, /auto等)
- 語言切換 (/language)
- @提及功能

### API Layer (API層)

#### api/main.py - FastAPI應用

**端點分類**:

1. **會話管理**
   - POST /sessions - 創建會話
   - GET /sessions/{id} - 獲取會話
   - DELETE /sessions/{id} - 刪除會話

2. **Agent管理**
   - POST /agents/preset - 從預設創建
   - POST /agents/custom - 創建自定義Agent
   - POST /agents/theme - 基於主題創建
   - GET /agents - 列出所有Agent
   - DELETE /agents/{name} - 刪除Agent

3. **對話消息**
   - POST /messages - 添加消息
   - GET /messages - 獲取歷史
   - DELETE /messages - 清除歷史

4. **Agent響應**
   - POST /agents/{name}/respond - 獲取單個響應
   - POST /conversation/round - 輪次對話
   - POST /conversation/auto - 自動對話

5. **實時通訊**
   - WS /ws/{session_id} - WebSocket連接

## 擴展指南

### 添加新功能

1. **添加新的Agent類型**
   ```python
   # 在 core/models.py 的 PREDEFINED_PERSONALITIES 添加
   "new_agent": AgentPersonality(
       name="Agent Name",
       role="Role",
       ...
   )
   ```

2. **添加新的服務方法**
   ```python
   # 在 core/services.py 的相應服務類添加
   class AgentService:
       def new_feature(self, ...):
           # 實現新功能
           pass
   ```

3. **添加新的API端點**
   ```python
   # 在 api/main.py 添加
   @app.post("/new-endpoint")
   async def new_endpoint(...):
       services = get_session_services(session_id)
       # 調用服務層
       return response
   ```

### 集成前端應用

#### REST API集成

```javascript
// 創建Agent
const response = await fetch('http://localhost:8000/agents/preset', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    preset_name: 'davinci',
    language: 'zh'
  })
});

// 發送消息並獲取響應
await fetch('http://localhost:8000/messages', {
  method: 'POST',
  body: JSON.stringify({
    sender: 'User',
    content: 'Hello!',
    is_human: true
  })
});

const agentResponse = await fetch(
  'http://localhost:8000/agents/Leonardo da Vinci/respond',
  { method: 'POST' }
);
```

#### WebSocket集成

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/my-session');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'agent_response') {
    console.log(`${data.sender}: ${data.content}`);
  }
};

ws.send(JSON.stringify({
  type: 'message',
  sender: 'User',
  content: 'Hello agents!',
  mentioned_agents: ['Leonardo da Vinci']
}));
```

### 添加持久化

使用 `api/persistence.py` 集成MongoDB：

```python
from api.persistence import get_persistence_service

persistence = get_persistence_service()

# 保存Agent
persistence.save_agent({
    "uid": agent.name,
    "name": agent.name,
    "system_prompt": agent.system_prompt
})

# 保存消息
persistence.save_message({
    "uid": f"{session_id}_{timestamp}",
    "content": message.content,
    "created_by": message.sender,
    "created_at": message.timestamp,
    "session_id": session_id
})
```

## 最佳實踐

### 1. 錯誤處理

```python
# 在服務層捕獲和處理錯誤
try:
    agent = self.agent_service.create_preset_agent(name)
    if not agent:
        raise ValueError(f"Unknown preset: {name}")
except Exception as e:
    # 記錄錯誤
    logger.error(f"Error creating agent: {e}")
    # 返回友好的錯誤消息
    return {"error": str(e)}
```

### 2. 日誌記錄

```python
import logging

logger = logging.getLogger(__name__)

# 記錄重要操作
logger.info(f"Created agent: {agent.name}")
logger.warning(f"Session {session_id} not found")
logger.error(f"Error in conversation: {e}")
```

### 3. 配置管理

使用環境變量和 `.env` 文件：

```python
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
```

### 4. 測試策略

```python
# 單元測試 - 測試核心邏輯
def test_agent_creation():
    service = AgentService()
    agent = service.create_preset_agent("davinci")
    assert agent.name == "Leonardo da Vinci"

# 集成測試 - 測試API端點
def test_api_create_agent():
    response = client.post("/agents/preset", 
        json={"preset_name": "davinci"})
    assert response.status_code == 200
```

## 性能優化建議

1. **緩存機制**
   - 緩存Agent創建結果
   - 緩存對話歷史
   - 使用Redis進行分佈式緩存

2. **異步處理**
   - 使用async/await處理API請求
   - WebSocket異步消息處理
   - 後台任務隊列（Celery）

3. **資源限制**
   - 限制單個會話的Agent數量
   - 限制對話歷史長度
   - 實現API速率限制

4. **負載均衡**
   - 多實例部署
   - 使用Nginx反向代理
   - Session sticky（會話粘性）

## 安全考慮

1. **API認證**
   - 實現JWT或API Key認證
   - 用戶權限管理

2. **輸入驗證**
   - 使用Pydantic嚴格驗證
   - 防止注入攻擊

3. **速率限制**
   - 防止API濫用
   - 保護OpenAI API配額

4. **敏感數據**
   - 不記錄API密鑰
   - 加密存儲用戶數據

## 部署指南

### Docker部署

```dockerfile
FROM python:3.10

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["python", "api/run.py"]
```

### 環境變量配置

```bash
# .env
OPENAI_API_KEY=sk-...
MODEL_NAME=gpt-3.5-turbo
API_HOST=0.0.0.0
API_PORT=8000
MONGODB_URI=mongodb://localhost:27017/
```

### 啟動服務

```bash
# 開發環境
python api/run.py

# 生產環境（使用gunicorn）
gunicorn -w 4 -k uvicorn.workers.UvicornWorker api.main:app
```

## 故障排除

### 常見問題

1. **Agent無法創建**
   - 檢查OPENAI_API_KEY是否設置
   - 確認網絡連接正常
   - 查看API配額

2. **WebSocket連接失敗**
   - 確認服務器運行在正確端口
   - 檢查防火牆設置
   - 驗證session_id正確

3. **MongoDB連接錯誤**
   - 檢查MONGODB_URI配置
   - 確認MongoDB服務運行
   - 驗證網絡連接

## 未來規劃

- [ ] 實現完整的用戶認證系統
- [ ] 添加Agent能力擴展（工具使用、記憶系統）
- [ ] 實現多模態支持（圖片、語音）
- [ ] 開發Web前端界面
- [ ] 支持Agent自定義工具和插件
- [ ] 實現分佈式部署
- [ ] 添加監控和分析功能

## 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. Fork本項目
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟Pull Request

## 授權

MIT License - 詳見LICENSE文件
