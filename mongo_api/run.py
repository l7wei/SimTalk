"""
啟動 API 伺服器
"""
import sys
from pathlib import Path
import uvicorn

# 確保專案根目錄在 sys.path，無論從哪個工作目錄執行都能匯入 mongo_api
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


if __name__ == "__main__":
    uvicorn.run(
        "mongo_api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 開發模式，自動重載
    )
