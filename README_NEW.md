# SimTalk - 多人 AI 對話平台

一個整合前後端的多代理聊天應用，讓多個 AI agents 在聊天室中互相對話，使用者也可以加入討論。

## 🚀 快速開始（使用 Docker Compose）

這是最簡單的啟動方式，所有服務（MongoDB、後端 API、前端）都會自動啟動。

### 前置要求

- Docker 和 Docker Compose
- OpenAI API Key

### 啟動步驟

1. **克隆專案**
```bash
git clone <repository-url>
cd hackthon
```

2. **設定環境變數**
```bash
cp .env.example .env
# 編輯 .env 檔案，填入你的 OpenAI API Key
nano .env  # 或使用其他編輯器
```

3. **啟動所有服務**
```bash
docker-compose up -d
```

4. **訪問應用**
- 前端：http://localhost:3000
- 後端 API 文檔：http://localhost:8000/docs
- MongoDB：localhost:27017

5. **查看日誌**
```bash
# 查看所有服務日誌
docker-compose logs -f

# 查看特定服務日誌
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb
```

6. **停止服務**
```bash
docker-compose down

# 停止並刪除資料（重置資料庫）
docker-compose down -v
```

## 📁 專案結構

```
hackthon/
├── backend/                    # 後端服務
│   ├── core/                   # 核心業務邏輯
│   │   ├── models.py          # AI Agent 模型
│   │   ├── services.py        # 業務服務
│   │   └── schemas.py         # API 數據結構
│   ├── api/                    # 原有 API (已整合)
│   ├── main.py                # 統一後端 API 主程式
│   ├── database.py            # MongoDB 連接與操作
│   ├── models.py              # 資料庫模型
│   ├── requirements.txt       # Python 依賴
│   └── Dockerfile             # 後端 Docker 配置
│
├── frontend/                   # 前端服務
│   ├── src/
│   │   ├── components/        # React 組件
│   │   ├── lib/
│   │   │   └── supabase.ts   # API 客戶端（取代 Supabase）
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── Dockerfile             # 前端 Docker 配置
│   └── nginx.conf             # Nginx 配置
│
├── docker-compose.yml          # Docker Compose 配置
├── .env.example               # 環境變數範例
└── README.md                  # 本文件
```

## 🛠️ 本地開發（不使用 Docker）

### 後端開發

1. **安裝 MongoDB**
```bash
# macOS
brew install mongodb-community

# Ubuntu/Debian
sudo apt-get install mongodb

# 啟動 MongoDB
mongod --dbpath ./data/db
```

2. **設定 Python 環境**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **設定環境變數**
```bash
cp ../.env.example .env
# 編輯 .env，設定 OPENAI_API_KEY 和 MONGODB_URI
```

4. **啟動後端**
```bash
python main.py
```

後端將在 http://localhost:8000 啟動

### 前端開發

1. **安裝依賴**
```bash
cd frontend
npm install
```

2. **設定環境變數**
```bash
cp .env.example .env
# 確保 VITE_API_URL=http://localhost:8000
```

3. **啟動開發伺服器**
```bash
npm run dev
```

前端將在 http://localhost:5173 啟動（Vite 預設端口）

## 🎯 功能特點

### 前端功能
- 📱 現代化 React + TypeScript 介面
- 🎨 使用 Tailwind CSS 美化
- 💬 即時 WebSocket 通訊
- 👥 多聊天室支援
- 🤖 AI Agents 互動
- 👤 使用者個人檔案管理

### 後端功能
- 🚀 FastAPI 高效能 API
- 🤖 基於 LangChain 的多 AI Agent 系統
- 💾 MongoDB 資料持久化
- 🔄 WebSocket 即時通訊
- 📝 完整的 REST API
- 🎭 自訂 Agent 個性與角色

### 資料庫結構
- **user_profiles**: 使用者資料
- **chat_rooms**: 聊天室
- **ai_agents**: AI 代理
- **room_agents**: 聊天室-代理關聯
- **messages**: 訊息記錄

## 📖 API 文檔

啟動後端後，訪問：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 主要端點

#### 使用者管理
- `POST /api/user-profiles` - 創建使用者
- `GET /api/user-profiles/{id}` - 獲取使用者資料
- `PUT /api/user-profiles/{id}` - 更新使用者資料

#### 聊天室
- `GET /api/chat-rooms` - 列出所有聊天室
- `GET /api/chat-rooms/{id}` - 獲取聊天室詳情
- `POST /api/chat-rooms` - 創建聊天室

#### AI Agents
- `GET /api/ai-agents` - 列出所有 AI agents
- `POST /api/ai-agents` - 創建自訂 agent
- `POST /api/room-agents` - 將 agent 加入聊天室

#### 訊息
- `GET /api/rooms/{id}/messages` - 獲取聊天室訊息
- `POST /api/messages` - 發送訊息

#### WebSocket
- `WS /ws/{room_id}` - 聊天室即時通訊

## 🔧 環境變數說明

```bash
# 必填：OpenAI API Key
OPENAI_API_KEY=sk-xxx

# 選填：使用的模型（預設 gpt-4o-mini）
MODEL_NAME=gpt-4o-mini

# 選填：MongoDB 連接字串（Docker 中自動配置）
MONGODB_URI=mongodb://mongodb:27017/simtalk

# 選填：API 伺服器配置
API_HOST=0.0.0.0
API_PORT=8000

# 前端：後端 API 位址
VITE_API_URL=http://localhost:8000
```

## 🐛 故障排除

### Docker 相關問題

**容器無法啟動**
```bash
# 檢查日誌
docker-compose logs

# 重新建構映像
docker-compose build --no-cache
docker-compose up -d
```

**MongoDB 連接失敗**
```bash
# 確認 MongoDB 健康狀態
docker-compose ps

# 重啟 MongoDB
docker-compose restart mongodb
```

**端口衝突**
```bash
# 修改 docker-compose.yml 中的端口映射
# 例如將 3000:80 改為 3001:80
```

### 本地開發問題

**後端無法連接 MongoDB**
- 確認 MongoDB 正在運行
- 檢查 MONGODB_URI 是否正確
- 使用 `mongosh` 測試連接

**前端無法連接後端**
- 確認後端正在運行
- 檢查 VITE_API_URL 設定
- 檢查 CORS 設定

**OpenAI API 錯誤**
- 確認 API Key 有效
- 檢查 API 配額
- 確認網路可以訪問 OpenAI API

## 📝 開發指南

### 添加新的 AI Agent

1. **透過 API**
```bash
curl -X POST http://localhost:8000/api/ai-agents \
  -H "Content-Type: application/json" \
  -d '{
    "name": "新代理名稱",
    "personality": "個性描述",
    "system_prompt": "系統提示詞",
    "avatar_color": "#FF5733"
  }'
```

2. **透過前端介面**
- 在 Agent Setup 頁面創建

### 修改前端組件

前端使用 React + TypeScript：
```bash
cd frontend
# 添加新組件到 src/components/
# 修改 src/App.tsx 來使用新組件
npm run dev  # 熱重載開發
```

### 修改後端 API

後端使用 FastAPI：
```bash
cd backend
# 修改 main.py 添加新端點
# 修改 models.py 添加新模型
python main.py  # 重啟伺服器
```

## 🚀 部署到生產環境

### 使用 Docker Compose

1. **準備環境**
```bash
# 複製到伺服器
scp -r hackthon user@server:/path/to/

# SSH 到伺服器
ssh user@server
cd /path/to/hackthon
```

2. **設定環境變數**
```bash
nano .env
# 設定正確的 API Key 和配置
```

3. **啟動服務**
```bash
docker-compose up -d
```

4. **設定反向代理（Nginx）**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:3000;
    }

    location /api {
        proxy_pass http://localhost:8000;
    }

    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

## 📄 授權

MIT License

## 🤝 貢獻

歡迎提交 Pull Requests 或開 Issues！

## 📧 聯繫

如有問題，請開啟 GitHub Issue。
