"""
FastAPI 主應用程式
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .agent_api import router as agent_router
from .user_api import router as user_router
from .chat_api import router as chat_router

app = FastAPI(
    title="ElevenLabs API",
    description="MongoDB API for ElevenLabs database (agent, user, chat collections)",
    version="1.0.0",
    redirect_slashes=False  # 禁用自動重定向，避免 307 redirect
)

# 設定 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生產環境中應該設定具體的來源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊路由
app.include_router(agent_router)
app.include_router(user_router)
app.include_router(chat_router)


@app.get("/")
async def root():
    """
    API 根路徑
    """
    return {
        "message": "ElevenLabs API",
        "version": "1.0.0",
        "endpoints": {
            "agents": "/agents",
            "users": "/users",
            "chats": "/chats"
        }
    }


@app.get("/health")
async def health_check():
    """
    健康檢查端點
    """
    try:
        from .database import get_database
        db = get_database()
        # 嘗試連接到資料庫
        db.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

