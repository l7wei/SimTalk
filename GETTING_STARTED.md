# 🎯 Getting Started - 開始使用指南

歡迎使用 Multi-Agent Chat！這個指南將幫助你快速上手。

## 📚 文檔導航

根據你的需求選擇合適的文檔：

| 文檔 | 適合誰 | 內容 |
|------|--------|------|
| [README.md](README.md) | 所有人 | 項目概覽和快速開始 |
| [QUICKSTART_GUIDE.md](QUICKSTART_GUIDE.md) | 新用戶 | 詳細的使用教程和常見問題 |
| [DEPLOYMENT.md](DEPLOYMENT.md) | 部署人員 | 完整的部署步驟和故障排除 |
| [SECURITY.md](SECURITY.md) | 運維人員 | 生產環境安全清單 |
| [API_DOCUMENTATION.md](API_DOCUMENTATION.md) | 開發者 | API 接口詳細說明 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 架構師 | 系統架構和設計說明 |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | 項目經理 | 項目總結和統計 |

## ⚡ 5 分鐘快速開始

### 前置要求
- ✅ Docker & Docker Compose
- ✅ OpenAI API Key

### 步驟 1: 獲取代碼

```bash
git clone https://github.com/l7wei/hackthon.git
cd hackthon
```

### 步驟 2: 配置環境

```bash
# 複製環境變數模板
cp .env.example .env

# 編輯並設置你的 OpenAI API Key
nano .env
# 或使用你喜歡的編輯器
# 將 OPENAI_API_KEY=your_openai_api_key_here
# 改為 OPENAI_API_KEY=sk-你的實際KEY
```

### 步驟 3: 啟動服務

```bash
# 方式 A: 使用自動腳本（推薦）
chmod +x start.sh
./start.sh

# 方式 B: 手動啟動
docker-compose up --build -d
```

### 步驟 4: 驗證部署

```bash
# 運行驗證腳本
chmod +x validate.sh
./validate.sh

# 或手動檢查
curl http://localhost:8000/health
```

### 步驟 5: 開始使用

打開瀏覽器訪問：
- 🌐 **應用界面**: http://localhost:3000
- 📚 **API 文檔**: http://localhost:8000/api/docs

## 🎮 第一次使用

### 1. 創建用戶資料

1. 訪問 http://localhost:3000
2. 點擊 "Get Started"
3. 輸入你的用戶名（如 "Demo User"）
4. 點擊 "Continue"

### 2. 創建或選擇聊天室

1. 點擊 "Create New Room"
2. 輸入房間名稱（如 "AI Brainstorm"）
3. 添加描述（可選）
4. 點擊 "Create"

### 3. 添加 AI Agents

在聊天室設置頁面：

1. **添加預設 Agent**:
   - 選擇 "Leonardo da Vinci"
   - 選擇 "Michelangelo"
   - 點擊 "Add Agent"

2. **或創建自定義 Agent**:
   - 輸入名稱（如 "Einstein"）
   - 選擇角色（如 "Physicist"）
   - 描述個性特徵
   - 定義說話風格

### 4. 開始對話

1. 輸入你的消息，例如：
   ```
   What is creativity?
   ```

2. Agents 會自動回應

3. 使用 @ 提及特定 Agent：
   ```
   @Leonardo 你對這個問題怎麼看？
   ```

## 🔧 常見操作

### 查看服務狀態

```bash
docker-compose ps
```

### 查看日誌

```bash
# 所有服務
docker-compose logs -f

# 特定服務
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 重啟服務

```bash
# 重啟所有
docker-compose restart

# 重啟特定服務
docker-compose restart backend
```

### 停止服務

```bash
# 保留數據
docker-compose down

# 刪除所有數據
docker-compose down -v
```

## 💡 使用技巧

### 1. 語言切換

創建 Agent 時可以指定語言：

```bash
curl -X POST "http://localhost:8000/api/rooms/{room_id}/agents/preset?preset_name=davinci&language=zh"
```

支持的語言：`zh`, `en`, `ja`, `es`, `fr`

### 2. 批量創建 Agents

基於主題自動創建多個 Agents：

```bash
curl -X POST "http://localhost:8000/api/rooms/{room_id}/agents/theme" \
  -H "Content-Type: application/json" \
  -d '{
    "theme": "Greek philosophers",
    "count": 3,
    "language": "zh"
  }'
```

### 3. 使用 API

查看完整的 API 文檔：http://localhost:8000/api/docs

示例 - 獲取所有聊天室：
```bash
curl http://localhost:8000/api/rooms
```

### 4. WebSocket 實時連接

前端自動使用 WebSocket，無需手動配置。

如果你想自己實現客戶端：
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/ROOM_ID');

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log(data);
};

ws.send(JSON.stringify({
  type: 'message',
  sender: 'User',
  content: 'Hello!',
  mentioned_agents: []
}));
```

## ⚠️ 常見問題

### 問題 1: 服務無法啟動

**檢查**:
```bash
# 檢查端口是否被占用
lsof -i :3000
lsof -i :8000
lsof -i :27017

# 停止占用的進程或修改端口
```

### 問題 2: OpenAI API 錯誤

**解決**:
1. 確認 API Key 正確
2. 檢查賬戶額度
3. 測試 API Key：
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### 問題 3: 前端無法連接後端

**檢查**:
```bash
# 測試後端
curl http://localhost:8000/health

# 查看日誌
docker-compose logs backend
docker-compose logs frontend
```

### 問題 4: MongoDB 連接失敗

**解決**:
```bash
# 重啟 MongoDB
docker-compose restart mongodb

# 查看日誌
docker-compose logs mongodb
```

## 📖 進階學習

完成基本使用後，你可以：

1. **學習 API** - 閱讀 [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
2. **了解架構** - 閱讀 [ARCHITECTURE.md](ARCHITECTURE.md)
3. **準備生產** - 閱讀 [SECURITY.md](SECURITY.md)
4. **自定義開發** - 修改源代碼並重新構建

## 🛠️ 開發模式

如果你想修改代碼：

### 後端開發

```bash
cd backend
pip install -r requirements.txt
export OPENAI_API_KEY=your_key
export MONGODB_URI=mongodb://localhost:27017/
uvicorn app.main:app --reload --port 8000
```

### 前端開發

```bash
cd frontend
npm install
npm run dev
# 訪問 http://localhost:5173
```

## 📊 系統架構

```
┌─────────────┐      ┌─────────────┐      ┌─────────────┐
│   Frontend  │─────▶│   Backend   │─────▶│   MongoDB   │
│   (React)   │      │  (FastAPI)  │      │             │
│   :3000     │      │   :8000     │      │   :27017    │
└─────────────┘      └─────────────┘      └─────────────┘
      │                     │
      │                     │
      └────── WebSocket ────┘
           (Real-time Chat)
```

## 🎯 下一步

根據你的目標選擇：

- **只是試用**: 繼續在 http://localhost:3000 探索
- **深入使用**: 閱讀 [QUICKSTART_GUIDE.md](QUICKSTART_GUIDE.md)
- **部署生產**: 閱讀 [DEPLOYMENT.md](DEPLOYMENT.md) 和 [SECURITY.md](SECURITY.md)
- **開發擴展**: 閱讀 [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **了解設計**: 閱讀 [ARCHITECTURE.md](ARCHITECTURE.md)

## 💬 獲取幫助

遇到問題？

1. 查看 [QUICKSTART_GUIDE.md](QUICKSTART_GUIDE.md) 的常見問題部分
2. 查看 [DEPLOYMENT.md](DEPLOYMENT.md) 的故障排除部分
3. 運行 `./validate.sh` 診斷系統
4. 查看日誌：`docker-compose logs -f`
5. 提交 [GitHub Issue](https://github.com/l7wei/hackthon/issues)

## ⭐ 反饋

如果這個項目對你有幫助，請：
- 給項目加星 ⭐
- 分享給朋友
- 提交改進建議

祝你使用愉快！🎉
