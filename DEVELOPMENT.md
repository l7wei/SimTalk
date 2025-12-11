# SimTalk 開發指南

## 專案架構

SimTalk 採用前後端分離架構，使用 MongoDB 作為資料庫。

```
SimTalk
├── Frontend (React + TypeScript)
│   ├── Vite 開發伺服器
│   ├── WebSocket 客戶端
│   └── REST API 客戶端
│
├── Backend (FastAPI + Python)
│   ├── REST API 端點
│   ├── WebSocket 伺服器
│   ├── LangChain AI Agents
│   └── MongoDB 操作
│
└── MongoDB (資料庫)
    ├── user_profiles
    ├── chat_rooms
    ├── ai_agents
    ├── room_agents
    └── messages
```

## 本地開發環境設置

### 方式一：使用 Docker Compose（推薦）

最簡單的方式，一鍵啟動所有服務：

```bash
# 1. 克隆專案
git clone <repository-url>
cd hackthon

# 2. 設定環境變數
cp .env.example .env
nano .env  # 添加 OPENAI_API_KEY

# 3. 啟動所有服務
./setup.sh  # 或 docker-compose up -d
```

### 方式二：分別開發前後端

適合需要頻繁修改代碼的開發場景。

#### 1. 啟動 MongoDB

```bash
# macOS
brew install mongodb-community
brew services start mongodb-community

# Linux
sudo systemctl start mongod

# 或使用 Docker
docker run -d -p 27017:27017 --name mongodb mongo:7
```

#### 2. 啟動後端

```bash
cd backend

# 創建虛擬環境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安裝依賴
pip install -r requirements.txt

# 設定環境變數
cp ../.env.example .env
nano .env  # 設定 OPENAI_API_KEY 和 MONGODB_URI=mongodb://localhost:27017/simtalk

# 啟動後端
python main.py
```

後端將在 http://localhost:8000 啟動

#### 3. 啟動前端

```bash
cd frontend

# 安裝依賴
npm install

# 設定環境變數
cp .env.example .env
# 確保 VITE_API_URL=http://localhost:8000

# 啟動開發伺服器
npm run dev
```

前端將在 http://localhost:5173 啟動

## 開發工作流程

### 修改後端代碼

1. **添加新的 API 端點**

編輯 `backend/main.py`：

```python
@app.get("/api/new-endpoint")
async def new_endpoint():
    return {"message": "Hello"}
```

2. **添加新的資料模型**

編輯 `backend/models.py`：

```python
class NewModel(BaseModel):
    name: str
    value: int
```

3. **重啟後端**

```bash
# 如果使用 Docker
docker-compose restart backend

# 如果本地開發
# Ctrl+C 停止，然後重新運行
python main.py
```

### 修改前端代碼

1. **添加新組件**

```bash
cd frontend/src/components
# 創建新的 .tsx 文件
```

2. **修改 API 客戶端**

編輯 `frontend/src/lib/supabase.ts` 添加新的 API 方法

3. **熱重載**

Vite 支援熱重載，修改後自動更新瀏覽器

### 查看日誌

```bash
# Docker 方式
docker-compose logs -f backend   # 後端日誌
docker-compose logs -f frontend  # 前端日誌
docker-compose logs -f mongodb   # 資料庫日誌

# 本地開發方式
# 後端：終端輸出
# 前端：瀏覽器控制台
```

## 資料庫操作

### 使用 MongoDB Shell

```bash
# 連接到 MongoDB
mongosh mongodb://localhost:27017/simtalk

# 查看所有集合
show collections

# 查詢資料
db.chat_rooms.find()
db.ai_agents.find()
db.messages.find().limit(10)

# 清空測試資料
db.messages.deleteMany({})

# 重置整個資料庫
use simtalk
db.dropDatabase()
```

### 資料庫結構

#### user_profiles
```javascript
{
  _id: ObjectId,
  name: String,
  interests: [String],
  occupation: String,
  bio: String,
  created_at: Date,
  updated_at: Date
}
```

#### chat_rooms
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  room_type: String,  // casual, creative, debate, philosophical
  is_active: Boolean,
  created_at: Date
}
```

#### ai_agents
```javascript
{
  _id: ObjectId,
  name: String,
  personality: String,
  system_prompt: String,
  avatar_color: String,
  created_at: Date
}
```

#### messages
```javascript
{
  _id: ObjectId,
  room_id: String,  // ObjectId as string
  agent_id: String,  // ObjectId as string (optional)
  user_profile_id: String,  // ObjectId as string (optional)
  content: String,
  is_user_message: Boolean,
  created_at: Date
}
```

## API 測試

### 使用 Swagger UI

訪問 http://localhost:8000/docs 可以直接測試所有 API 端點

### 使用 curl

```bash
# 獲取所有聊天室
curl http://localhost:8000/api/chat-rooms

# 創建使用者資料
curl -X POST http://localhost:8000/api/user-profiles \
  -H "Content-Type: application/json" \
  -d '{
    "name": "測試使用者",
    "interests": ["AI", "聊天"],
    "occupation": "開發者"
  }'

# 發送訊息
curl -X POST http://localhost:8000/api/messages \
  -H "Content-Type: application/json" \
  -d '{
    "room_id": "房間ID",
    "content": "你好！",
    "is_user_message": true
  }'
```

### WebSocket 測試

使用瀏覽器控制台：

```javascript
// 連接到聊天室
const ws = new WebSocket('ws://localhost:8000/ws/房間ID');

// 接收訊息
ws.onmessage = (event) => {
  console.log('收到:', JSON.parse(event.data));
};

// 發送訊息
ws.send(JSON.stringify({
  type: 'message',
  sender: 'User',
  content: '你好！',
  user_profile_id: '使用者ID'
}));
```

## 常見問題

### 後端無法啟動

**錯誤：ModuleNotFoundError**
```bash
# 確保安裝了所有依賴
pip install -r requirements.txt
```

**錯誤：Cannot connect to MongoDB**
```bash
# 確認 MongoDB 正在運行
docker ps  # 檢查容器
mongosh  # 測試連接
```

### 前端無法連接後端

**CORS 錯誤**
- 檢查 backend/main.py 中的 CORS 設定
- 確認 VITE_API_URL 正確

**WebSocket 連接失敗**
- 確認後端正在運行
- 檢查瀏覽器控制台的錯誤訊息
- 確認房間 ID 正確

### OpenAI API 錯誤

**錯誤：Invalid API Key**
- 檢查 .env 中的 OPENAI_API_KEY
- 確認 API Key 有效且有額度

**錯誤：Rate limit exceeded**
- 降低請求頻率
- 升級 OpenAI 計畫

## 部署

### Docker 部署（推薦）

```bash
# 在伺服器上
git clone <repository-url>
cd hackthon
nano .env  # 設定生產環境變數
docker-compose up -d
```

### 手動部署

#### 後端

```bash
cd backend
pip install -r requirements.txt
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

#### 前端

```bash
cd frontend
npm install
npm run build
# 將 dist/ 目錄部署到 nginx 或其他靜態伺服器
```

## 效能優化

### 後端優化

1. **使用連接池**
   - MongoDB 連接池已配置
   - 可調整 motor 的 maxPoolSize

2. **快取常用資料**
   - 考慮使用 Redis 快取聊天室資料
   - 快取 AI Agent 配置

3. **非同步處理**
   - 已使用 async/await
   - WebSocket 訊息異步廣播

### 前端優化

1. **代碼分割**
   - Vite 已自動處理
   - 考慮路由級別的懶加載

2. **減少 API 調用**
   - 使用 WebSocket 接收更新
   - 本地快取聊天室資料

3. **優化渲染**
   - 使用 React.memo 減少重渲染
   - 虛擬滾動長訊息列表

## 貢獻指南

1. Fork 專案
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 授權

MIT License
