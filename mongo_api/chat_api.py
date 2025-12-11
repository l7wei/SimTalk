"""
Chat API 路由
"""
from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
from .models import Chat, ChatCreate, ChatUpdate
from .database import get_database

router = APIRouter(prefix="/chats", tags=["chats"])


@router.post("", response_model=Chat, status_code=status.HTTP_201_CREATED)
async def create_chat(chat: ChatCreate):
    """
    創建新的 Chat
    """
    db = get_database()
    collection = db["chat"]
    
    # 檢查 uid 是否已存在
    if collection.find_one({"uid": chat.uid}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chat with uid '{chat.uid}' already exists"
        )
    
    # 如果未提供 created_at，使用當前時間
    chat_dict = chat.model_dump()
    if chat_dict.get("created_at") is None:
        chat_dict["created_at"] = datetime.now()
    
    # 插入新 chat
    result = collection.insert_one(chat_dict)
    
    if result.inserted_id:
        return Chat(**chat_dict)
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create chat"
        )


@router.get("", response_model=List[Chat])
async def get_all_chats(
    created_by: Optional[str] = Query(None, description="篩選特定 user 或 agent 的 chats"),
    limit: Optional[int] = Query(None, description="限制返回數量"),
    skip: Optional[int] = Query(0, description="跳過的數量")
):
    """
    取得所有 Chats，支援篩選和分頁
    """
    db = get_database()
    collection = db["chat"]
    
    # 建立查詢條件
    query = {}
    if created_by:
        query["created_by"] = created_by
    
    # 查詢並排序（最新的在前）
    cursor = collection.find(query).sort("created_at", -1)
    
    # 分頁
    if skip:
        cursor = cursor.skip(skip)
    if limit:
        cursor = cursor.limit(limit)
    
    chats = list(cursor)
    # 移除 MongoDB 的 _id 欄位
    for chat in chats:
        chat.pop("_id", None)
    
    return chats


@router.get("/{uid}", response_model=Chat)
async def get_chat(uid: str):
    """
    根據 uid 取得單一 Chat
    """
    db = get_database()
    collection = db["chat"]
    
    chat = collection.find_one({"uid": uid})
    
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat with uid '{uid}' not found"
        )
    
    chat.pop("_id", None)
    return chat


@router.put("/{uid}", response_model=Chat)
async def update_chat(uid: str, chat_update: ChatUpdate):
    """
    更新 Chat
    """
    db = get_database()
    collection = db["chat"]

    # 檢查 chat 是否存在
    existing_chat = collection.find_one({"uid": uid})
    if not existing_chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Chat with uid '{uid}' not found"
        )

    # 建立更新字典（只包含提供的欄位）
    update_dict = {}
    if chat_update.content is not None:
        update_dict["content"] = chat_update.content

    if not update_dict:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )

    # 執行更新
    result = collection.update_one(
        {"uid": uid},
        {"$set": update_dict}
    )

    if result.modified_count > 0:
        # 取得更新後的 chat
        updated_chat = collection.find_one({"uid": uid})
        updated_chat.pop("_id", None)
        return updated_chat
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update chat"
        )


# @router.delete("/{uid}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_chat(uid: str):
#     """
#     刪除 Chat
#     """
#     db = get_database()
#     collection = db["chat"]
    
#     result = collection.delete_one({"uid": uid})
    
#     if result.deleted_count == 0:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Chat with uid '{uid}' not found"
#         )
    
#     return None

