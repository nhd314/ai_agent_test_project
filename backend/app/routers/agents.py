from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.agent import Agent, AgentCreate, AgentUpdate
from app.services.agent_service import AgentService
from app.core.dependencies import get_current_user

router = APIRouter()
agent_service = AgentService()

@router.get("/", response_model=List[Agent])
async def get_agents(current_user = Depends(get_current_user)):
    """获取所有智能体列表"""
    return await agent_service.get_all_agents()

@router.get("/{agent_id}", response_model=Agent)
async def get_agent(agent_id: str, current_user = Depends(get_current_user)):
    """获取指定智能体详情"""
    agent = await agent_service.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent

@router.post("/", response_model=Agent)
async def create_agent(agent: AgentCreate, current_user = Depends(get_current_user)):
    """创建新的智能体"""
    return await agent_service.create_agent(agent)

@router.put("/{agent_id}", response_model=Agent)
async def update_agent(agent_id: str, agent: AgentUpdate, current_user = Depends(get_current_user)):
    """更新智能体配置"""
    updated_agent = await agent_service.update_agent(agent_id, agent)
    if not updated_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return updated_agent

@router.delete("/{agent_id}")
async def delete_agent(agent_id: str, current_user = Depends(get_current_user)):
    """删除智能体"""
    success = await agent_service.delete_agent(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"message": "Agent deleted successfully"}