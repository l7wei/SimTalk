# 專案遷移指南

本文檔說明如何從舊的專案結構遷移到新的整合架構。

## 舊結構 vs 新結構

### 舊結構
```
hackthon/
├── simtalk-main/     # 前端 (使用 Supabase)
├── api/              # FastAPI 後端
├── core/             # 核心邏輯
├── cli/              # CLI 工具
├── mongo_api/        # MongoDB API
└── requirements.txt
```

### 新結構
```
hackthon/
├── backend/          # 整合後端
│   ├── core/        # 核心邏輯 (從舊的 core/ 複製)
│   ├── api/         # 舊的 API (保留供參考)
│   ├── main.py      # 新的統一 API
│   ├── database.py  # MongoDB 操作
│   └── models.py    # 資料模型
├── frontend/         # 整合前端
│   └── src/lib/supabase.ts  # API 客戶端 (取代 Supabase)
└── docker-compose.yml
```

## 主要變更

### 1. 前端變更

**舊方式 (Supabase)**
```typescript
import { supabase } from '@supabase/supabase-js';

const { data, error } = await supabase
  .from('chat_rooms')
  .select('*');
```

**新方式 (FastAPI)**
```typescript
import { apiClient } from '../lib/supabase';

const rooms = await apiClient.getChatRooms();
```

### 2. 後端變更

**舊方式 (多個獨立服務)**
- `api/main.py` - FastAPI 端點
- `mongo_api/` - MongoDB CRUD
- 需要分別啟動

**新方式 (統一服務)**
- `backend/main.py` - 所有功能整合
- 自動連接 MongoDB
- 一鍵啟動

### 3. 資料庫變更

**舊方式 (Supabase PostgreSQL)**
- 使用 Supabase 托管
- PostgreSQL 資料庫
- Row Level Security

**新方式 (本地 MongoDB)**
- Docker Compose 管理
- MongoDB 資料庫
- 簡單的權限控制

## 遷移步驟

### 如果你已有舊版本的代碼

1. **備份現有資料**
```bash
# 如果使用 Supabase，從控制台導出資料
# 如果使用本地 MongoDB，執行：
mongodump --db=simtalk --out=backup/
```

2. **更新代碼**
```bash
git pull origin main
```

3. **設定環境**
```bash
cp .env.example .env
nano .env  # 添加 OPENAI_API_KEY
```

4. **啟動新系統**
```bash
./setup.sh
# 或
docker-compose up -d
```

5. **遷移資料（如果需要）**
```bash
# 使用提供的遷移腳本（如果有資料要遷移）
# 或手動重新創建聊天室和 agents
```

### 如果你是新安裝

直接跟隨 README_NEW.md 的快速開始指南即可。

## 功能對應表

| 舊功能 | 新位置 | 說明 |
|--------|--------|------|
| CLI 工具 | `cli/` (保留) | 可選使用 |
| FastAPI 端點 | `backend/main.py` | 統一入口 |
| Supabase 調用 | `frontend/src/lib/supabase.ts` | API 客戶端 |
| MongoDB CRUD | `backend/database.py` | 數據操作 |
| Agent 邏輯 | `backend/core/` | 不變 |

## API 端點變更

### 舊端點 (分散)
- Agents: `/agents/*`
- Messages: `/messages/*`
- MongoDB: `http://localhost:8001/api/*`

### 新端點 (統一)
所有端點都在 `http://localhost:8000/api/*`

```
POST   /api/user-profiles
GET    /api/chat-rooms
GET    /api/ai-agents
POST   /api/messages
WS     /ws/{room_id}
```

完整 API 文檔：http://localhost:8000/docs

## WebSocket 變更

### 舊方式
```javascript
// Supabase Realtime
const channel = supabase
  .channel('room:123')
  .on('postgres_changes', ...)
  .subscribe();
```

### 新方式
```javascript
// 直接 WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/room_id');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  // 處理訊息
};
```

## 環境變數變更

### 舊的 .env
```bash
OPENAI_API_KEY=...
SUPABASE_URL=...
SUPABASE_ANON_KEY=...
```

### 新的 .env
```bash
OPENAI_API_KEY=...
MODEL_NAME=gpt-4o-mini
MONGODB_URI=mongodb://mongodb:27017/simtalk
VITE_API_URL=http://localhost:8000
```

## 故障排除

### 問題：前端找不到 API

**解決方案：**
檢查 `frontend/.env` 中的 `VITE_API_URL` 設定

### 問題：MongoDB 連接失敗

**解決方案：**
```bash
# 檢查 MongoDB 是否運行
docker-compose ps mongodb

# 重啟 MongoDB
docker-compose restart mongodb
```

### 問題：舊資料遺失

**解決方案：**
新系統會自動創建默認的聊天室和 agents。如需遷移舊資料，請聯繫開發團隊。

## 回滾到舊版本

如果遇到問題需要回滾：

```bash
# 切換到舊的 commit
git checkout <舊的commit hash>

# 或切換到舊的分支
git checkout old-version
```

## 常見問題

**Q: 新系統支援所有舊功能嗎？**
A: 是的，所有核心功能都已整合。某些管理功能可能有介面變更。

**Q: 需要重新創建所有資料嗎？**
A: 是的，新系統使用 MongoDB 而非 PostgreSQL。但系統會自動創建默認資料。

**Q: CLI 工具還能用嗎？**
A: 可以，CLI 工具保留在 `cli/` 目錄中，可獨立使用。

**Q: 可以同時運行新舊系統嗎？**
A: 可以，只要使用不同的端口。修改 docker-compose.yml 中的端口映射即可。

## 獲取幫助

如有問題，請：
1. 查看 DEVELOPMENT.md
2. 查看 README_NEW.md
3. 在 GitHub 開 Issue
4. 查看 Docker 日誌: `docker-compose logs`
