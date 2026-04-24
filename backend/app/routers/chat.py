from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.models.chat import ChatSession, Message, MessageCreate, ChatSessionCreate
from app.services.enhanced_chat_service import EnhancedChatService
from app.services.enhanced_knowledge_service import get_knowledge_service
from app.core.dependencies import get_current_user

router = APIRouter()

# 获取EnhancedChatService单例
def get_chat_service():
    return EnhancedChatService()

@router.get("/sessions", response_model=List[ChatSession])
async def get_chat_sessions(current_user = Depends(get_current_user), chat_service: EnhancedChatService = Depends(get_chat_service)):
    """获取用户的聊天会话列表"""
    return await chat_service.get_user_sessions(current_user.id)

@router.get("/sessions", response_model=List[ChatSession])
async def get_chat_sessions(current_user = Depends(get_current_user), chat_service: EnhancedChatService = Depends(get_chat_service)):
    """获取用户的聊天会话列表"""
    return await chat_service.get_user_sessions(current_user.id)

@router.get("/sessions/{session_id}", response_model=ChatSession)
async def get_chat_session(session_id: str, current_user = Depends(get_current_user), chat_service: EnhancedChatService = Depends(get_chat_service)):
    """获取指定聊天会话详情"""
    session = await chat_service.get_session(session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@router.post("/sessions", response_model=ChatSession)
async def create_chat_session(session_data: ChatSessionCreate, current_user = Depends(get_current_user), chat_service: EnhancedChatService = Depends(get_chat_service)):
    """创建新的聊天会话"""
    return await chat_service.create_session(session_data.agent_id, current_user.id)

@router.post("/sessions/{session_id}/message", response_model=Message)
async def send_message(
    session_id: str,
    message: MessageCreate,
    current_user = Depends(get_current_user),
    chat_service: EnhancedChatService = Depends(get_chat_service)
):
    """发送消息到聊天会话"""
    # 验证会话所有权
    session = await chat_service.get_session(session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Session not found")

    # 使用增强的聊天服务进行RAG
    return await chat_service.send_message_with_rag(session_id, message.message)

@router.delete("/sessions/{session_id}")
async def delete_chat_session(session_id: str, current_user = Depends(get_current_user), chat_service: EnhancedChatService = Depends(get_chat_service)):
    """删除聊天会话"""
    success = await chat_service.delete_session(session_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"message": "Session deleted successfully"}

# 添加文档路由
from app.routers.document_routes import router as document_router

# 将文档路由挂载到 /api/documents
api_router = APIRouter()
api_router.include_router(document_router, prefix="/documents", tags=["documents"])