# 🚀 Quick Start Guide - 快速開始指南

## 📦 一鍵啟動 (One-Click Start)

```bash
# 1. 克隆專案
git clone https://github.com/l7wei/hackthon.git
cd hackthon

# 2. 設置 OpenAI API Key
# 編輯 .env 文件，將 OPENAI_API_KEY 設置為你的實際 API Key
nano .env  # 或使用其他編輯器

# 3. 啟動所有服務
./start.sh
```

就這麼簡單！服務將在以下地址可用：

- 🌐 **前端**: http://localhost:3000
- 🔧 **後端 API**: http://localhost:8000/api/docs
- ❤️ **健康檢查**: http://localhost:8000/health

## 📋 系統需求

- Docker 20.10+
- Docker Compose 2.0+
- 8GB RAM（推薦）
- OpenAI API Key

## 🎯 使用流程

### 1. 創建聊天室

訪問 http://localhost:3000，會看到歡迎頁面：

1. 點擊 "Get Started"
2. 輸入你的用戶名
3. 創建或選擇一個聊天室

### 2. 添加 AI Agents

進入聊天室設置頁面：

1. 選擇預設 Agent（如 Leonardo da Vinci, Michelangelo）
2. 或創建自定義 Agent
3. 每個 Agent 都有獨特的個性和說話風格

### 3. 開始對話

1. 輸入消息並發送
2. Agents 會自動回應
3. 使用 `@agent_name` 提及特定 Agent

## 🛠️ 進階使用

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
docker-compose logs -f mongodb
```

### 重啟服務

```bash
# 重啟所有服務
docker-compose restart

# 重啟特定服務
docker-compose restart backend
```

### 停止服務

```bash
# 停止但保留數據
docker-compose down

# 停止並刪除所有數據
docker-compose down -v
```

### 重新構建

```bash
# 當代碼更新後重新構建
docker-compose up --build -d
```

## 🔍 API 測試

### 使用 curl 測試 API

```bash
# 健康檢查
curl http://localhost:8000/health

# 獲取所有聊天室
curl http://localhost:8000/api/rooms

# 創建聊天室
curl -X POST "http://localhost:8000/api/rooms?name=測試房間&description=這是一個測試"

# 獲取 Agent 預設
curl http://localhost:8000/api/agents/presets
```

### 使用 API 文檔

訪問 http://localhost:8000/api/docs 查看完整的 API 文檔和交互式測試界面。

## 🐛 常見問題

### 問題：MongoDB 連接失敗

**解決方案**：
```bash
# 重啟 MongoDB
docker-compose restart mongodb

# 查看 MongoDB 日誌
docker-compose logs mongodb
```

### 問題：前端無法連接後端

**解決方案**：
1. 檢查後端是否運行：`curl http://localhost:8000/health`
2. 檢查 nginx 配置：`docker-compose logs frontend`
3. 重啟前端：`docker-compose restart frontend`

### 問題：OpenAI API 錯誤

**解決方案**：
1. 確認 `.env` 文件中的 `OPENAI_API_KEY` 正確
2. 檢查 API Key 是否有效
3. 確認賬戶有足夠的額度

### 問題：端口被占用

**解決方案**：
```bash
# 檢查端口占用
lsof -i :3000
lsof -i :8000
lsof -i :27017

# 修改 docker-compose.yml 中的端口映射
# 例如將 3000:80 改為 3001:80
```

## 📊 數據持久化

所有數據存儲在 Docker volumes 中：

```bash
# 查看 volumes
docker volume ls | grep hackathon

# 備份數據
docker run --rm -v hackthon_mongodb_data:/data -v $(pwd):/backup ubuntu tar czf /backup/mongodb-backup.tar.gz /data

# 恢復數據
docker run --rm -v hackthon_mongodb_data:/data -v $(pwd):/backup ubuntu tar xzf /backup/mongodb-backup.tar.gz -C /
```

## 🔄 更新和維護

### 更新代碼

```bash
# 拉取最新代碼
git pull origin main

# 重新構建並啟動
docker-compose down
docker-compose up --build -d
```

### 清理系統

```bash
# 刪除所有未使用的資源
docker system prune -a

# 只刪除本專案的容器和網絡
docker-compose down

# 刪除本專案的所有資源（包括數據）
docker-compose down -v
docker system prune -a
```

## 🎓 教學視頻

（待添加）

## 💡 提示和技巧

1. **性能優化**：使用 `gpt-4o-mini` 模型以獲得更快的響應和更低的成本
2. **多語言支持**：在創建 Agent 時可以指定語言（zh, en, ja, es, fr）
3. **批量創建 Agent**：使用 API 的 `/api/rooms/{room_id}/agents/theme` 端點基於主題自動創建多個 Agents
4. **WebSocket 連接**：前端自動使用 WebSocket 進行實時通信，無需手動刷新

## 📞 獲取幫助

- 📖 查看完整文檔：[README_NEW.md](README_NEW.md)
- 🐛 報告問題：[GitHub Issues](https://github.com/l7wei/hackthon/issues)
- 💬 參與討論：[GitHub Discussions](https://github.com/l7wei/hackthon/discussions)

## ⭐ 下一步

完成基本設置後，你可以：

1. 探索不同的 Agent 預設
2. 創建自定義 Agent
3. 嘗試多 Agent 對話
4. 測試不同的語言設置
5. 使用 API 構建自己的應用

祝你使用愉快！🎉
