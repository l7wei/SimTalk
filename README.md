# Multi-Agent Chat Service - 多代理聊天服務

> **🎉 全新整合版本** - 前後端完整整合，使用 Docker Compose 一鍵部署！

一個基於 LangChain 的多代理聊天系統，包含完整的前端界面、後端 API 和 MongoDB 數據持久化。專為黑客松演示和快速原型開發設計。

## ✨ 特點

### 🎯 核心功能
- 🤖 **多代理對話** - 多個 AI agents 可以在群組中互相對話
- 💬 **實時通信** - 基於 WebSocket 的即時聊天
- 🎨 **現代化界面** - React + TypeScript 打造的響應式 UI
- 🗄️ **數據持久化** - MongoDB 存儲所有對話歷史
- 🐳 **容器化部署** - Docker Compose 一鍵啟動所有服務

### 🛠️ 技術棧

**後端**
- FastAPI - 現代化 Python Web 框架
- LangChain - AI Agent 編排框架
- OpenAI GPT - 語言模型
- MongoDB - NoSQL 數據庫
- WebSocket - 實時通信

**前端**
- React 18 - UI 框架
- TypeScript - 類型安全
- Vite - 快速構建工具
- Tailwind CSS - 樣式框架
- Lucide React - 圖標庫

**基礎設施**
- Docker & Docker Compose - 容器化
- Nginx - 反向代理和靜態文件服務

## 🚀 快速開始

### 方式一：使用自動腳本（推薦）

```bash
# 1. 克隆項目
git clone https://github.com/l7wei/hackthon.git
cd hackthon

# 2. 配置 OpenAI API Key
nano .env  # 編輯 OPENAI_API_KEY=your_actual_key

# 3. 一鍵啟動
./start.sh
```

### 方式二：手動啟動

```bash
# 1. 確保已安裝 Docker 和 Docker Compose

# 2. 配置環境變數
cp .env.example .env
nano .env  # 設置 OPENAI_API_KEY

# 3. 啟動服務
docker-compose up --build -d

# 4. 驗證部署
./validate.sh
```

### 訪問服務

- 🌐 **前端界面**: http://localhost:3000
- 📚 **API 文檔**: http://localhost:8000/api/docs
- ❤️ **健康檢查**: http://localhost:8000/health
- 🗄️ **MongoDB**: localhost:27017

## 📁 項目結構

```
hackthon/
├── backend/                 # Python FastAPI 後端
│   ├── app/
│   │   ├── core/           # 核心業務邏輯（Agent、Chat 服務）
│   │   ├── database.py     # MongoDB 數據庫操作
│   │   └── main.py         # FastAPI 主應用
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/               # React 前端
│   ├── src/
│   │   ├── components/    # React 組件
│   │   ├── lib/           # API 客戶端
│   │   └── App.tsx
│   ├── Dockerfile
│   └── nginx.conf
│
├── docker-compose.yml      # Docker Compose 配置
├── start.sh               # 快速啟動腳本
├── validate.sh            # 系統驗證腳本
└── .env                   # 環境變數配置
```

## 📖 詳細文檔

- 📘 [完整部署指南](README_NEW.md) - 詳細的安裝、配置和使用說明
- 🚀 [快速開始指南](QUICKSTART_GUIDE.md) - 常見問題和使用技巧
- 🏗️ [架構文檔](ARCHITECTURE.md) - 系統架構和設計說明
- 📡 [API 文檔](API_DOCUMENTATION.md) - API 接口詳細說明

## 🎮 使用示例

### 創建聊天室並添加 Agents

```bash
# 使用 API
curl -X POST "http://localhost:8000/api/rooms?name=我的聊天室"

# 添加預設 Agent（達文西）
curl -X POST "http://localhost:8000/api/rooms/{room_id}/agents/preset?preset_name=davinci&language=zh"
```

### 通過界面使用

1. 訪問 http://localhost:3000
2. 創建用戶資料
3. 選擇或創建聊天室
4. 添加 AI Agents
5. 開始對話！

## 🛠️ 開發指南

### 本地開發（不使用 Docker）

#### 後端開發

```bash
cd backend
pip install -r requirements.txt
export OPENAI_API_KEY=your_key
export MONGODB_URI=mongodb://localhost:27017/
uvicorn app.main:app --reload --port 8000
```

#### 前端開發

```bash
cd frontend
npm install
npm run dev
# 訪問 http://localhost:5173
```

### 查看日誌

```bash
docker-compose logs -f              # 所有服務
docker-compose logs -f backend      # 只看後端
docker-compose logs -f frontend     # 只看前端
```

### 重啟服務

```bash
docker-compose restart              # 重啟所有
docker-compose restart backend      # 重啟後端
```

### 停止服務

```bash
docker-compose down                 # 停止服務
docker-compose down -v              # 停止並刪除數據
```

## 🎯 可用的 Agent 預設

- `davinci` - Leonardo da Vinci (文藝復興藝術家)
- `michelangelo` - Michelangelo (雕塑大師)
- `engineer` - Alex Chen (軟件工程師)
- `designer` - Maya Rodriguez (UI/UX 設計師)
- `product_manager` - Jordan Kim (產品經理)

也可以創建自定義 Agent！

## 🐛 故障排除

### MongoDB 連接問題

```bash
docker-compose restart mongodb
docker-compose logs mongodb
```

### OpenAI API 錯誤

確保 `.env` 文件中正確設置了 `OPENAI_API_KEY`

### 端口被占用

修改 `docker-compose.yml` 中的端口映射：
- 前端：`3000:80` → `3001:80`
- 後端：`8000:8000` → `8001:8000`

### 完整驗證

```bash
./validate.sh
```

## 📊 系統要求

- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **RAM**: 建議 8GB+
- **存儲**: 至少 5GB 可用空間
- **網絡**: 需要訪問 OpenAI API

## 🔐 安全注意事項

- ⚠️ 不要將包含真實 API Key 的 `.env` 文件提交到 Git
- ⚠️ 生產環境請更新 CORS 設置
- ⚠️ 為 MongoDB 添加認證（生產環境）
- ⚠️ 使用環境變數管理所有敏感配置

## 🤝 貢獻

歡迎提交 Pull Request 和 Issue！

### 開發流程

1. Fork 項目
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 📜 許可證

MIT License - 查看 [LICENSE](LICENSE) 文件了解詳情

## 🙏 致謝

- [LangChain](https://langchain.com/) - AI Agent 框架
- [FastAPI](https://fastapi.tiangolo.com/) - Web 框架
- [React](https://react.dev/) - UI 框架
- [OpenAI](https://openai.com/) - GPT 模型

## 📞 聯繫方式

- GitHub Issues: [提交問題](https://github.com/l7wei/hackthon/issues)
- GitHub Discussions: [參與討論](https://github.com/l7wei/hackthon/discussions)

---

**注意**: 這是黑客松演示版本，專為本地開發和快速原型設計。生產環境部署需要額外的安全配置。

Made with ❤️ for Hackathon
