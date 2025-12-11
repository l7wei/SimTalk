# Multi-Agent Chat - 前後端整合版本

一個完整的多代理聊天系統，使用 FastAPI + React + MongoDB，完全容器化部署。

## 🏗️ 專案架構

```
hackthon/
├── backend/                 # Python FastAPI 後端
│   ├── app/
│   │   ├── core/           # 核心業務邏輯
│   │   ├── api/            # API 端點（已廢棄，整合到 main.py）
│   │   ├── database.py     # MongoDB 數據庫操作
│   │   └── main.py         # FastAPI 主應用
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/               # React + TypeScript 前端
│   ├── src/
│   │   ├── components/    # React 組件
│   │   ├── lib/           # API 客戶端
│   │   └── App.tsx
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
│
├── docker-compose.yml      # Docker Compose 配置
├── .env                    # 環境變數配置
└── README_NEW.md          # 本文檔

```

## 🚀 快速開始

### 前置需求

- Docker & Docker Compose
- OpenAI API Key

### 1. 配置環境變數

編輯 `.env` 文件，設置你的 OpenAI API Key：

```bash
OPENAI_API_KEY=your_actual_openai_api_key_here
MODEL_NAME=gpt-4o-mini
```

### 2. 啟動服務

```bash
# 構建並啟動所有服務
docker-compose up --build

# 或者在後台運行
docker-compose up -d --build
```

### 3. 訪問應用

- **前端界面**: http://localhost:3000
- **後端 API 文檔**: http://localhost:8000/api/docs
- **健康檢查**: http://localhost:8000/health
- **MongoDB**: localhost:27017

### 4. 停止服務

```bash
# 停止服務
docker-compose down

# 停止並刪除數據卷（清除所有數據）
docker-compose down -v
```

## 📋 功能特點

### 後端 (FastAPI + MongoDB)

- ✅ RESTful API 接口
- ✅ WebSocket 實時通信
- ✅ MongoDB 持久化存儲
- ✅ 多 Agent 管理
- ✅ LangChain 集成
- ✅ CORS 支持
- ✅ 健康檢查端點

### 前端 (React + TypeScript)

- ✅ 現代化 UI 界面
- ✅ WebSocket 實時聊天
- ✅ Agent 管理界面
- ✅ 房間管理
- ✅ 用戶個人資料
- ✅ 響應式設計

## 🔧 開發模式

### 本地開發（不使用 Docker）

#### 後端開發

```bash
cd backend

# 安裝依賴
pip install -r requirements.txt

# 確保 MongoDB 運行中
# 設置環境變數
export OPENAI_API_KEY=your_key
export MONGODB_URI=mongodb://localhost:27017/

# 運行後端
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端開發

```bash
cd frontend

# 安裝依賴
npm install

# 設置環境變數
export VITE_API_URL=http://localhost:8000
export VITE_WS_URL=ws://localhost:8000

# 運行開發服務器
npm run dev
```

## 📡 API 端點

### 房間管理

- `POST /api/rooms` - 創建聊天室
- `GET /api/rooms` - 獲取所有聊天室
- `GET /api/rooms/{room_id}` - 獲取特定聊天室

### Agent 管理

- `POST /api/rooms/{room_id}/agents/preset` - 創建預設 Agent
- `POST /api/rooms/{room_id}/agents/custom` - 創建自定義 Agent
- `GET /api/rooms/{room_id}/agents` - 獲取房間的所有 Agents
- `DELETE /api/rooms/{room_id}/agents/{agent_id}` - 刪除 Agent
- `GET /api/agents/presets` - 獲取所有預設 Agent

### 消息管理

- `POST /api/rooms/{room_id}/messages` - 發送消息
- `GET /api/rooms/{room_id}/messages` - 獲取房間消息
- `POST /api/rooms/{room_id}/agents/{agent_name}/respond` - 獲取 Agent 回應

### WebSocket

- `WS /ws/{room_id}` - WebSocket 連接進行實時聊天

### 用戶管理

- `POST /api/profiles` - 創建用戶資料
- `GET /api/profiles/{profile_id}` - 獲取用戶資料

## 🗄️ 數據庫架構

### MongoDB 集合

#### chat_rooms
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  created_at: DateTime,
  updated_at: DateTime
}
```

#### messages
```javascript
{
  _id: ObjectId,
  room_id: String,
  sender: String,
  content: String,
  is_human: Boolean,
  agent_id: String (optional),
  created_at: DateTime
}
```

#### agents
```javascript
{
  _id: ObjectId,
  room_id: String,
  name: String,
  role: String,
  personality_traits: String,
  speaking_style: String,
  background: String,
  language: String,
  created_at: DateTime
}
```

#### user_profiles
```javascript
{
  _id: ObjectId,
  username: String,
  avatar_url: String,
  created_at: DateTime
}
```

## 🐛 故障排除

### MongoDB 連接問題

```bash
# 檢查 MongoDB 容器狀態
docker-compose ps

# 查看 MongoDB 日誌
docker-compose logs mongodb

# 重啟 MongoDB
docker-compose restart mongodb
```

### 後端 API 問題

```bash
# 查看後端日誌
docker-compose logs backend

# 重啟後端
docker-compose restart backend

# 檢查健康狀態
curl http://localhost:8000/health
```

### 前端問題

```bash
# 查看前端日誌
docker-compose logs frontend

# 重新構建前端
docker-compose up -d --build frontend
```

### OpenAI API 問題

確保 `.env` 文件中的 `OPENAI_API_KEY` 正確設置：

```bash
# 檢查環境變數
docker-compose config | grep OPENAI
```

## 📊 監控和日誌

```bash
# 查看所有服務日誌
docker-compose logs -f

# 查看特定服務日誌
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb

# 查看服務狀態
docker-compose ps
```

## 🔒 安全注意事項

1. **永遠不要** 將包含真實 API Key 的 `.env` 文件提交到 Git
2. 生產環境中更新 CORS 設置，只允許特定域名
3. 使用環境變數管理敏感配置
4. 考慮為 MongoDB 添加認證

## 📝 環境變數說明

| 變數名 | 說明 | 默認值 |
|--------|------|--------|
| `OPENAI_API_KEY` | OpenAI API 密鑰 | 必填 |
| `MODEL_NAME` | 使用的模型名稱 | `gpt-4o-mini` |
| `MONGODB_URI` | MongoDB 連接字符串 | `mongodb://mongodb:27017/` |
| `API_HOST` | API 主機地址 | `0.0.0.0` |
| `API_PORT` | API 端口 | `8000` |
| `VITE_API_URL` | 前端 API 地址 | `http://localhost:8000` |
| `VITE_WS_URL` | WebSocket 地址 | `ws://localhost:8000` |

## 🎯 下一步

- [ ] 添加用戶認證
- [ ] 實現消息編輯和刪除
- [ ] 添加文件上傳功能
- [ ] 實現聊天歷史搜索
- [ ] 添加更多預設 Agent
- [ ] 優化前端 UI/UX
- [ ] 添加單元測試和集成測試
- [ ] 設置 CI/CD 流程

## 📄 許可證

MIT License

## 🤝 貢獻

歡迎提交 Pull Requests 和 Issues！
