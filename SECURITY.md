# 🔒 安全檢查清單 (Security Checklist)

本文檔列出了將應用從開發環境遷移到生產環境時必須考慮的安全措施。

## ⚠️ 當前配置（開發環境）

當前配置專為本地開發和黑客松演示設計，**不適合直接用於生產環境**。

### 已知的安全問題

1. **CORS 配置開放** - 允許所有域名訪問 API
2. **MongoDB 無認證** - 數據庫沒有用戶名和密碼保護
3. **無 HTTPS** - 使用純 HTTP 通信
4. **環境變數明文** - API Key 在 `.env` 文件中明文存儲
5. **無用戶認證** - 任何人都可以創建和訪問聊天室
6. **無速率限制** - API 端點沒有請求頻率限制
7. **日誌記錄不足** - 缺少安全審計日誌

## 🛡️ 生產環境安全清單

### 第一優先級（必須）

- [ ] **限制 CORS 域名**
  ```python
  # backend/app/main.py
  app.add_middleware(
      CORSMiddleware,
      allow_origins=[
          "https://yourdomain.com",
          "https://www.yourdomain.com"
      ],
      allow_credentials=True,
      allow_methods=["GET", "POST", "PUT", "DELETE"],
      allow_headers=["*"],
  )
  ```

- [ ] **MongoDB 認證**
  ```yaml
  # docker-compose.yml
  mongodb:
    environment:
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: ${MONGO_PASSWORD}
      MONGO_INITDB_DATABASE: multi_agent_chat
  
  backend:
    environment:
      - MONGODB_URI=mongodb://admin:${MONGO_PASSWORD}@mongodb:27017/
  ```

- [ ] **使用 Docker Secrets**
  ```yaml
  # docker-compose.yml
  secrets:
    openai_api_key:
      file: ./secrets/openai_api_key.txt
    mongo_password:
      file: ./secrets/mongo_password.txt
  
  services:
    backend:
      secrets:
        - openai_api_key
      environment:
        - OPENAI_API_KEY_FILE=/run/secrets/openai_api_key
  ```

- [ ] **配置 HTTPS/SSL**
  - 使用 Let's Encrypt 或其他 SSL 證書
  - 配置 Nginx 或使用 Traefik 作為反向代理
  - 強制 HTTPS 重定向

- [ ] **設置防火牆規則**
  - 只開放必要的端口（80, 443）
  - 限制 MongoDB 端口（27017）只能從內部訪問
  - 使用雲服務商的安全組設置

### 第二優先級（強烈推薦）

- [ ] **實現用戶認證**
  - JWT 或 OAuth2 認證
  - 用戶註冊和登錄流程
  - Session 管理

- [ ] **API 速率限制**
  ```python
  # 使用 slowapi 或 fastapi-limiter
  from slowapi import Limiter, _rate_limit_exceeded_handler
  from slowapi.util import get_remote_address
  
  limiter = Limiter(key_func=get_remote_address)
  app.state.limiter = limiter
  
  @app.get("/api/rooms")
  @limiter.limit("5/minute")
  async def list_rooms():
      ...
  ```

- [ ] **輸入驗證和清理**
  - 使用 Pydantic 模型驗證所有輸入
  - 防止 SQL/NoSQL 注入
  - XSS 保護

- [ ] **錯誤處理**
  - 不要在錯誤消息中洩露敏感信息
  - 記錄詳細錯誤但只返回通用消息給客戶端

- [ ] **審計日誌**
  ```python
  # 記錄所有關鍵操作
  import logging
  
  logger = logging.getLogger(__name__)
  
  @app.post("/api/rooms")
  async def create_room(...):
      logger.info(f"User {user_id} created room {room_id}")
      ...
  ```

- [ ] **定期備份**
  - 自動化 MongoDB 備份
  - 測試恢復流程
  - 異地備份存儲

### 第三優先級（建議）

- [ ] **資源限制**
  ```yaml
  # docker-compose.yml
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

- [ ] **健康檢查增強**
  - 檢查 MongoDB 連接
  - 檢查 OpenAI API 可達性
  - 記錄健康狀態歷史

- [ ] **監控和告警**
  - 使用 Prometheus + Grafana
  - 設置關鍵指標告警
  - 錯誤率監控

- [ ] **內容安全策略 (CSP)**
  ```nginx
  # nginx.conf
  add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';";
  ```

- [ ] **安全標頭**
  ```python
  # backend/app/main.py
  @app.middleware("http")
  async def add_security_headers(request: Request, call_next):
      response = await call_next(request)
      response.headers["X-Content-Type-Options"] = "nosniff"
      response.headers["X-Frame-Options"] = "DENY"
      response.headers["X-XSS-Protection"] = "1; mode=block"
      response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
      return response
  ```

- [ ] **依賴項安全掃描**
  ```bash
  # Python 依賴
  pip install safety
  safety check
  
  # Node 依賴
  npm audit
  ```

## 🔍 安全測試

### 自動化掃描

```bash
# Docker 鏡像漏洞掃描
docker scan hackathon-backend
docker scan hackathon-frontend

# Python 依賴檢查
pip install bandit safety
bandit -r backend/
safety check -r backend/requirements.txt

# JavaScript 依賴檢查
cd frontend && npm audit
```

### 手動測試

- [ ] SQL/NoSQL 注入測試
- [ ] XSS 攻擊測試
- [ ] CSRF 攻擊測試
- [ ] 認證繞過測試
- [ ] 授權漏洞測試
- [ ] 敏感數據洩露測試

## 📋 環境變數管理

### 開發環境
```bash
# .env.development
OPENAI_API_KEY=sk-dev-key
MONGODB_URI=mongodb://localhost:27017/
```

### 生產環境
```bash
# 使用環境變數管理服務
# 例如: AWS Secrets Manager, HashiCorp Vault, 等

# 或使用 Docker secrets
echo "your-api-key" | docker secret create openai_api_key -
```

## 🚨 事件響應計劃

### 如果 API Key 洩露

1. **立即撤銷** - 在 OpenAI 控制台撤銷 API Key
2. **創建新 Key** - 生成新的 API Key
3. **更新配置** - 更新生產環境配置
4. **審計日誌** - 檢查可疑的 API 使用
5. **通知團隊** - 通知相關人員

### 如果數據庫被入侵

1. **隔離系統** - 立即停止受影響的服務
2. **評估損害** - 確定哪些數據被訪問
3. **恢復備份** - 從最近的乾淨備份恢復
4. **修補漏洞** - 修復導致入侵的安全問題
5. **通知用戶** - 如果用戶數據受影響，按法律要求通知

## 📚 參考資源

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)
- [MongoDB Security Checklist](https://docs.mongodb.com/manual/administration/security-checklist/)

## ✅ 上線前檢查

在部署到生產環境前，確保：

- [ ] 所有「第一優先級」項目已完成
- [ ] 至少 70% 的「第二優先級」項目已完成
- [ ] 進行了安全掃描和漏洞測試
- [ ] 有事件響應計劃
- [ ] 有備份和恢復流程
- [ ] 團隊了解安全最佳實踐
- [ ] 有監控和告警系統

---

**重要提醒**: 這個檢查清單不是完整的安全解決方案，而是一個起點。根據你的具體需求和威脅模型，可能需要額外的安全措施。

**建議**: 在部署到生產環境前，請專業的安全團隊進行滲透測試和安全審計。
