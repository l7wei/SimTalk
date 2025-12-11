"""
Agent API 路由
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime
from .models import Agent, AgentCreate, AgentUpdate
from .database import get_database

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("", response_model=Agent, status_code=status.HTTP_201_CREATED)
async def create_agent(agent: AgentCreate):
    """
    創建新的 Agent
    """
    db = get_database()
    collection = db["agent"]
    
    # 檢查 uid 是否已存在
    if collection.find_one({"uid": agent.uid}):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Agent with uid '{agent.uid}' already exists"
        )
    
    # 插入新 agent
    agent_dict = agent.model_dump()
    result = collection.insert_one(agent_dict)
    
    if result.inserted_id:
        return agent
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create agent"
        )


@router.get("", response_model=List[Agent])
async def get_all_agents():
    """
    取得所有 Agents
    """
    db = get_database()
    collection = db["agent"]
    
    agents = list(collection.find({}))
    # 移除 MongoDB 的 _id 欄位
    for agent in agents:
        agent.pop("_id", None)
    
    return agents


@router.get("/{uid}", response_model=Agent)
async def get_agent(uid: str):
    """
    根據 uid 取得單一 Agent
    """
    db = get_database()
    collection = db["agent"]
    
    agent = collection.find_one({"uid": uid})
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with uid '{uid}' not found"
        )
    
    agent.pop("_id", None)
    return agent


@router.put("/{uid}", response_model=Agent)
async def update_agent(uid: str, agent_update: AgentUpdate):
    """
    更新 Agent
    """
    db = get_database()
    collection = db["agent"]
    
    # 檢查 agent 是否存在
    existing_agent = collection.find_one({"uid": uid})
    if not existing_agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent with uid '{uid}' not found"
        )
    
    # 建立更新字典（只包含提供的欄位）
    update_dict = {}
    if agent_update.name is not None:
        update_dict["name"] = agent_update.name
    if agent_update.system_prompt is not None:
        update_dict["system_prompt"] = agent_update.system_prompt
    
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
        # 取得更新後的 agent
        updated_agent = collection.find_one({"uid": uid})
        updated_agent.pop("_id", None)
        return updated_agent
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update agent"
        )


# @router.delete("/{uid}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_agent(uid: str):
#     """
#     刪除 Agent
#     """
#     db = get_database()
#     collection = db["agent"]
    
#     result = collection.delete_one({"uid": uid})
    
#     if result.deleted_count == 0:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail=f"Agent with uid '{uid}' not found"
#         )
    
#     return None

