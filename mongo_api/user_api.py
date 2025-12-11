"""
User API 路由
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from .models import User, UserCreate, UserUpdate
from .database import get_database

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate):
    """
    創建新的 User
    """
    db = get_database()
    collection = db["user"]
    
    # 檢查 uid 是否已存在
    if collection.find_one({"uid": user.uid}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with uid '{user.uid}' already exists"
        )
    
    # 插入新 user
    user_dict = user.model_dump()
    result = collection.insert_one(user_dict)
    
    if result.inserted_id:
        return user
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user"
        )


@router.get("", response_model=List[User])
async def get_all_users():
    """
    取得所有 Users
    """
    db = get_database()
    collection = db["user"]
    
    users = list(collection.find({}))
    # 移除 MongoDB 的 _id 欄位
    for user in users:
        user.pop("_id", None)
    
    return users


@router.get("/{uid}", response_model=User)
async def get_user(uid: str):
    """
    根據 uid 取得單一 User
    """
    db = get_database()
    collection = db["user"]
    
    user = collection.find_one({"uid": uid})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with uid '{uid}' not found"
        )
    
    user.pop("_id", None)
    return user


@router.put("/{uid}", response_model=User)
async def update_user(uid: str, user_update: UserUpdate):
    """
    更新 User
    """
    db = get_database()
    collection = db["user"]
    
    # 檢查 user 是否存在
    existing_user = collection.find_one({"uid": uid})
    if not existing_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with uid '{uid}' not found"
        )
    
    # 建立更新字典（只包含提供的欄位）
    update_dict = {}
    if user_update.name is not None:
        update_dict["name"] = user_update.name
    if user_update.preference is not None:
        update_dict["preference"] = user_update.preference
    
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
        # 取得更新後的 user
        updated_user = collection.find_one({"uid": uid})
        updated_user.pop("_id", None)
        return updated_user
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update user"
        )


@router.delete("/{uid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(uid: str):
    """
    刪除 User
    """
    db = get_database()
    collection = db["user"]
    
    result = collection.delete_one({"uid": uid})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with uid '{uid}' not found"
        )
    
    return None

