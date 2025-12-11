"""
MongoDB 資料庫連接模組
"""
from pymongo import MongoClient
from pymongo.database import Database
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB 連接設定（從 .env 檔案讀取，如果沒有則使用預設值）
MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = "elevenlabs"

# 全域資料庫連接
_client: Optional[MongoClient] = None
_database: Optional[Database] = None


def get_database() -> Database:
    """
    取得 MongoDB 資料庫實例（單例模式）
    """
    global _client, _database
    
    if _database is None:
        _client = MongoClient(MONGODB_URI)
        _database = _client[DATABASE_NAME]
    
    return _database


def close_connection():
    """
    關閉 MongoDB 連接
    """
    global _client, _database
    
    if _client:
        _client.close()
        _client = None
        _database = None

