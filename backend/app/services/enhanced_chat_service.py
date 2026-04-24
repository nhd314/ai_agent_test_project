from typing import List, Optional
import uuid
from datetime import datetime
from app.models.chat import ChatSession, Message, MessageCreate
from app.services.agent_service import AgentService
from app.services.knowledge_service import get_knowledge_service

class EnhancedChatService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._sessions = []
            cls._instance._agent_service = AgentService()
            cls._instance._knowledge_service = get_knowledge_service()
        return cls._instance

    def __init__(self):
        # 避免重复初始化
        if not hasattr(self, '_sessions'):
            self.sessions = []
            self.agent_service = AgentService()
            self.knowledge_service = get_knowledge_service()

    async def get_user_sessions(self, user_id: str) -> List[ChatSession]:
        """获取用户的会话列表"""
        return [session for session in self._sessions if session.user_id == user_id]

    async def get_session(self, session_id: str) -> Optional[ChatSession]:
        """获取指定会话"""
        for session in self._sessions:
            if session.id == session_id:
                return session
        return None

    async def create_session(self, agent_id: str, user_id: str) -> ChatSession:
        """创建会话"""
        agent = await self._agent_service.get_agent(agent_id)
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
        self._sessions.append(session)
        return session

    async def send_message_with_rag(self, session_id: str, message_content: str) -> Message:
        """发送消息并使用RAG增强"""
        session = await self.get_session(session_id)
        if not session:
            raise ValueError("Session not found")

        # 添加用户消息
        user_message = Message(
            id=str(uuid.uuid4()),
            role="user",
            content=message_content,
            timestamp=datetime.utcnow()
        )
        session.messages.append(user_message)

        # 获取智能体配置
        agent = await self._agent_service.get_agent(session.agent_id)
        if not agent:
            raise ValueError("Agent not found")

        # 搜索相关知识
        rag_context = await self._search_relevant_knowledge(agent, message_content)

        # 构建提示词
        system_prompt = agent.config.get("system_role", "")
        if rag_context:
            system_prompt += f"\n\n相关知识：\n{rag_context}"

        # 生成AI回复
        # 这里应该调用实际的AI模型
        # 简化处理，返回RAG增强的回复
        assistant_content = self._generate_ai_response(agent, message_content, rag_context)

        assistant_message = Message(
            id=str(uuid.uuid4()),
            role="assistant",
            content=assistant_content,
            timestamp=datetime.utcnow()
        )
        session.messages.append(assistant_message)
        session.updated_at = datetime.utcnow()

        return assistant_message

    async def _search_relevant_knowledge(self, agent, query: str) -> str:
        """搜索相关知识"""
        knowledge_bases = agent.config.get("knowledge_bases", [])
        if not knowledge_bases:
            return ""

        try:
            search_results = await self._knowledge_service.search_knowledge_bases(
                query=query,
                knowledge_base_ids=knowledge_bases,
                top_k=3
            )

            # 格式化搜索结果
            context_parts = []
            for result in search_results["results"]:
                context_parts.append(f"文档: {result['document']}\n{result['content']}\n")

            return "\n".join(context_parts) if context_parts else ""

        except Exception as e:
            print(f"搜索知识库失败: {e}")
            return ""

    def _generate_ai_response(self, agent, user_message: str, rag_context: str) -> str:
        """生成AI回复（简化版本）"""
        base_responses = {
            "assistant": "感谢您的提问。我已经根据您的知识库信息进行了回答。",
            "expert": "作为专家，我基于您提供的知识库信息进行分析如下：",
            "analyst": "通过分析您的知识库内容，我得出以下结论：",
            "translator": "根据您提供的文档内容，翻译结果如下：",
            "customer_service": "感谢您的咨询。根据我们的知识库信息："
        }

        response_type = agent.type
        base_response = base_responses.get(response_type, base_responses["assistant"])

        if rag_context:
            return f"{base_response}\n\n{rag_context}"
        else:
            return f"{base_response}\n\n很抱歉，我在知识库中没有找到相关信息。请提供更多细节或检查知识库内容。"

    async def delete_session(self, session_id: str, user_id: str) -> bool:
        """删除会话"""
        session = await self.get_session(session_id)
        if not session or session.user_id != user_id:
            return False

        self.sessions.remove(session)
        return True