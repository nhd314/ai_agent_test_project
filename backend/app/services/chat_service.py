from typing import List, Optional
import uuid
from datetime import datetime
from app.models.chat import ChatSession, Message, MessageCreate
from app.services.agent_service import AgentService

class ChatService:
    def __init__(self):
        self.sessions: List[ChatSession] = []

    async def get_user_sessions(self, user_id: str) -> List[ChatSession]:
        """获取用户的会话列表"""
        return [session for session in self.sessions if session.user_id == user_id]

    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """获取指定会话"""
        for session in self.sessions:
            if session.id == session_id:
                return session
        return None

    async def create_session(self, agent_id: str, user_id: str) -> ChatSession:
        """创建会话"""
        agent_service = AgentService()
        agent = await agent_service.get_agent(agent_id)
        if not agent:
            raise ValueError("Agent not found")

        session = ChatSession(
            id=str(uuid.uuid4()),
            title=f"Chat with {agent.name}",
            agent_id=agent_id,
            user_id=user_id,
            messages=[],
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.sessions.append(session)
        return session

    async def send_message(self, session_id: str, message_content: str) -> Message:
        """发送消息"""
        session = await self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")

        user_message = Message(
            id=str(uuid.uuid4()),
            role="user",
            content=message_content,
            timestamp=datetime.utcnow()
        )
        session.messages.append(user_message)
        session.updated_at = datetime.utcnow()

        # TODO: 调用AI模型生成回复
        assistant_message = Message(
            id=str(uuid.uuid4()),
            role="assistant",
            content="This is a placeholder response. AI integration will be implemented.",
            timestamp=datetime.utcnow()
        )
        session.messages.append(assistant_message)
        session.updated_at = datetime.utcnow()

        return assistant_message

    async def delete_session(self, session_id: str, user_id: str) -> bool:
        """删除会话"""
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            return False

        self.sessions.remove(session)
        return True