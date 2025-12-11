# 🚀 部署指南 (Deployment Guide)

本文檔提供完整的部署步驟，確保系統可以順利運行。

## 📋 前置檢查清單

在開始部署前，請確認以下項目：

- [ ] 已安裝 Docker (版本 20.10+)
- [ ] 已安裝 Docker Compose (版本 2.0+)
- [ ] 有可用的 OpenAI API Key
- [ ] 至少 8GB RAM
- [ ] 至少 5GB 可用磁盤空間
- [ ] 端口 3000, 8000, 27017 未被占用

## 🎯 部署步驟

### Step 1: 克隆項目

```bash
git clone https://github.com/l7wei/hackthon.git
cd hackthon
```

### Step 2: 配置環境變數

```bash
# 複製環境變數模板
cp .env.example .env

# 編輯 .env 文件
nano .env  # 或使用你喜歡的編輯器
```

**必須配置的變數：**

```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx  # 替換為你的實際 API Key
MODEL_NAME=gpt-4o-mini                  # 推薦使用這個模型（成本較低）
```

**其他變數（通常不需要修改）：**

```bash
MONGODB_URI=mongodb://mongodb:27017/    # Docker 內部連接
API_HOST=0.0.0.0
API_PORT=8000
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

### Step 3: 檢查端口可用性

```bash
# 檢查端口是否被占用
lsof -i :3000   # 前端
lsof -i :8000   # 後端
lsof -i :27017  # MongoDB

# 如果端口被占用，有兩個選擇：
# 1. 停止占用端口的服務
# 2. 修改 docker-compose.yml 中的端口映射
```

### Step 4: 構建和啟動服務

#### 方式 A: 使用自動腳本（推薦）

```bash
chmod +x start.sh
./start.sh
```

#### 方式 B: 手動啟動

```bash
# 構建並啟動所有服務
docker-compose up --build -d

# 查看服務狀態
docker-compose ps

# 查看日誌
docker-compose logs -f
```

### Step 5: 驗證部署

```bash
# 運行驗證腳本
chmod +x validate.sh
./validate.sh
```

或手動驗證：

```bash
# 測試後端健康檢查
curl http://localhost:8000/health

# 測試前端
curl http://localhost:3000

# 測試 API 文檔
open http://localhost:8000/api/docs  # macOS
# 或在瀏覽器中訪問 http://localhost:8000/api/docs
```

### Step 6: 訪問應用

打開瀏覽器訪問：

1. **前端界面**: http://localhost:3000
2. **API 文檔**: http://localhost:8000/api/docs

## 🔧 常見部署問題

### 問題 1: Docker 命令權限錯誤

**症狀**: `permission denied while trying to connect to the Docker daemon socket`

**解決方案**:
```bash
# 將用戶添加到 docker 組
sudo usermod -aG docker $USER

# 重新登錄或執行
newgrp docker

# 或使用 sudo
sudo docker-compose up --build -d
```

### 問題 2: 端口已被占用

**症狀**: `Bind for 0.0.0.0:3000 failed: port is already allocated`

**解決方案**:

1. 找出占用端口的進程：
```bash
lsof -i :3000
```

2. 選項 A - 停止占用的進程：
```bash
kill -9 <PID>
```

3. 選項 B - 修改端口映射：
編輯 `docker-compose.yml`：
```yaml
frontend:
  ports:
    - "3001:80"  # 改為 3001
```

### 問題 3: MongoDB 連接失敗

**症狀**: Backend logs 顯示 `Error connecting to MongoDB`

**解決方案**:
```bash
# 重啟 MongoDB
docker-compose restart mongodb

# 等待 MongoDB 啟動
sleep 10

# 重啟後端
docker-compose restart backend

# 查看 MongoDB 日誌
docker-compose logs mongodb
```

### 問題 4: 前端顯示 API 連接錯誤

**症狀**: 前端無法連接到後端

**解決方案**:
```bash
# 1. 檢查後端是否運行
docker-compose ps backend

# 2. 測試後端健康檢查
curl http://localhost:8000/health

# 3. 檢查 nginx 配置
docker-compose exec frontend cat /etc/nginx/conf.d/default.conf

# 4. 查看前端日誌
docker-compose logs frontend

# 5. 重啟前端
docker-compose restart frontend
```

### 問題 5: OpenAI API 錯誤

**症狀**: `AuthenticationError` 或 `Invalid API key`

**解決方案**:
```bash
# 1. 確認 API Key 正確
cat .env | grep OPENAI_API_KEY

# 2. 測試 API Key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer YOUR_API_KEY"

# 3. 重新配置並重啟
nano .env  # 更新 API Key
docker-compose restart backend
```

### 問題 6: 構建失敗

**症狀**: Docker 構建過程中出錯

**解決方案**:
```bash
# 清理 Docker 緩存
docker system prune -a

# 重新構建
docker-compose build --no-cache

# 重新啟動
docker-compose up -d
```

## 📊 監控和維護

### 查看服務狀態

```bash
# 所有服務狀態
docker-compose ps

# 資源使用情況
docker stats
```

### 查看日誌

```bash
# 實時查看所有日誌
docker-compose logs -f

# 查看特定服務
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mongodb

# 查看最近 100 行
docker-compose logs --tail=100
```

### 重啟服務

```bash
# 重啟所有服務
docker-compose restart

# 重啟特定服務
docker-compose restart backend
docker-compose restart frontend
docker-compose restart mongodb
```

### 更新代碼

```bash
# 拉取最新代碼
git pull origin main

# 停止服務
docker-compose down

# 重新構建並啟動
docker-compose up --build -d
```

### 備份數據

```bash
# 備份 MongoDB 數據
docker run --rm \
  -v hackthon_mongodb_data:/data \
  -v $(pwd):/backup \
  ubuntu tar czf /backup/mongodb-backup-$(date +%Y%m%d).tar.gz /data

# 列出備份
ls -lh mongodb-backup-*.tar.gz
```

### 恢復數據

```bash
# 恢復 MongoDB 數據
docker run --rm \
  -v hackthon_mongodb_data:/data \
  -v $(pwd):/backup \
  ubuntu tar xzf /backup/mongodb-backup-YYYYMMDD.tar.gz -C /

# 重啟服務
docker-compose restart mongodb
```

## 🔒 生產環境配置

如果要部署到生產環境，需要額外配置：

### 1. 環境變數安全

```bash
# 使用更安全的方式管理環境變數
# 例如使用 Docker secrets 或環境變數管理服務
```

### 2. CORS 配置

編輯 `backend/app/main.py`：

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-domain.com"],  # 指定允許的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 3. MongoDB 認證

修改 `docker-compose.yml`：

```yaml
mongodb:
  environment:
    MONGO_INITDB_ROOT_USERNAME: admin
    MONGO_INITDB_ROOT_PASSWORD: your_secure_password
    MONGO_INITDB_DATABASE: multi_agent_chat
```

### 4. HTTPS 配置

使用 Nginx 或 Traefik 作為反向代理，配置 SSL 證書。

### 5. 資源限制

在 `docker-compose.yml` 中添加：

```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

## 📈 性能優化

### 1. 使用更快的模型

在 `.env` 中設置：
```bash
MODEL_NAME=gpt-4o-mini  # 最快且最便宜
```

### 2. 調整 MongoDB 緩存

```yaml
mongodb:
  command: mongod --wiredTigerCacheSizeGB 2
```

### 3. 前端構建優化

已經在 Dockerfile 中使用了多階段構建和 gzip 壓縮。

## ✅ 部署檢查清單

部署完成後，請確認：

- [ ] 所有服務都在運行（`docker-compose ps`）
- [ ] 後端健康檢查通過（`curl http://localhost:8000/health`）
- [ ] 前端可以訪問（`http://localhost:3000`）
- [ ] API 文檔可以訪問（`http://localhost:8000/api/docs`）
- [ ] 可以創建聊天室
- [ ] 可以添加 Agents
- [ ] 可以發送和接收消息
- [ ] WebSocket 連接正常
- [ ] MongoDB 數據持久化正常

## 🎓 下一步

部署成功後，你可以：

1. 閱讀 [快速開始指南](QUICKSTART_GUIDE.md) 學習如何使用
2. 查看 [API 文檔](http://localhost:8000/api/docs) 了解所有 API
3. 閱讀 [README_NEW.md](README_NEW.md) 了解更多細節
4. 開始創建你的第一個 AI Agent 對話！

## 💬 獲取幫助

遇到問題？

- 查看 [故障排除指南](#常見部署問題)
- 運行 `./validate.sh` 診斷問題
- 查看服務日誌：`docker-compose logs -f`
- 提交 [GitHub Issue](https://github.com/l7wei/hackthon/issues)

祝部署順利！🎉
