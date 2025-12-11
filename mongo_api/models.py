"""
資料模型定義
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class Agent(BaseModel):
    """Agent 模型"""
    uid: str
    name: str
    system_prompt: str


class AgentCreate(BaseModel):
    """創建 Agent 的請求模型"""
    uid: str
    name: str
    system_prompt: str


class AgentUpdate(BaseModel):
    """更新 Agent 的請求模型"""
    name: Optional[str] = None
    system_prompt: Optional[str] = None


class User(BaseModel):
    """User 模型"""
    uid: str
    name: str
    preference: Dict[str, Any]


class UserCreate(BaseModel):
    """創建 User 的請求模型"""
    uid: str
    name: str
    preference: Dict[str, Any] = Field(default_factory=dict)


class UserUpdate(BaseModel):
    """更新 User 的請求模型"""
    name: Optional[str] = None
    preference: Optional[Dict[str, Any]] = None


class Chat(BaseModel):
    """Chat 模型"""
    uid: str
    content: str
    created_by: str  # user 或 agent id
    created_at: datetime


class ChatCreate(BaseModel):
    """創建 Chat 的請求模型"""
    uid: str
    content: str
    created_by: str  # user 或 agent id
    created_at: Optional[datetime] = None  # 如果未提供，將使用當前時間


class ChatUpdate(BaseModel):
    """更新 Chat 的請求模型"""
    content: Optional[str] = None

