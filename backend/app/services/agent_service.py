from typing import List, Optional
import uuid
from datetime import datetime
from app.models.agent import Agent, AgentCreate, AgentUpdate
from app.core.security import get_password_hash

class AgentService:
    _instance = None
    _agents = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._agents = []
            # 初始化默认智能体
            cls._instance._init_default_agents()
        return cls._instance

    async def get_all_agents(self) -> List[Agent]:
        """获取所有智能体"""
        return self._agents
    def _init_default_agents(self):
        """初始化默认智能体"""
        # 从数据库或其他地方加载已存在的agents
        # 这里暂时硬编码一个测试agent
        import uuid
        from datetime import datetime
        from app.models.agent import Agent

        # 检查是否已有agents
        if len(self._agents) == 0:
            # 创建一个测试agent
            test_agent = Agent(
                id='0cf9541f-251b-4774-b423-9eb059059042',
                name='测试',
                description='测试测试测试测试测试',
                type='assistant',
                model='gpt-3.5-turbo',
                config={
                    'system_role': '测试测试测试测试',
                    'temperature': 0.7,
                    'max_tokens': 2000,
                    'knowledge_bases': []
                },
                created_at=datetime.utcnow()
            )
            self._agents.append(test_agent)

            # 再添加一个
            test_agent2 = Agent(
                id='0266a399-b5e2-40ce-880e-a01505609892',
                name='测试11',
                description='测试11测试11测试11测试11',
                type='assistant',
                model='gpt-3.5-turbo',
                config={
                    'system_role': '测试11测试11',
                    'temperature': 0.7,
                    'max_tokens': 2000,
                    'knowledge_bases': ['8683ed4b-2034-4d28-80e6-4aa6927ca891']
                },
                created_at=datetime.utcnow()
            )
            self._agents.append(test_agent2)

    async def get_agent(self, agent_id: str) -> Optional[Agent]:
        """获取指定智能体"""
        for agent in self._agents:
            if agent.id == agent_id:
                return agent
        return None

    async def create_agent(self, agent_data: AgentCreate) -> Agent:
        """创建智能体"""
        agent = Agent(
            id=str(uuid.uuid4()),
            name=agent_data.name,
            description=agent_data.description,
            type=agent_data.type,
            model=agent_data.model,
            config=agent_data.config,
            created_at=datetime.utcnow()
        )
        self._agents.append(agent)
        return agent

    async def update_agent(self, agent_id: str, agent_data: AgentUpdate) -> Optional[Agent]:
        """更新智能体"""
        agent = await self.get_agent(agent_id)
        if not agent:
            return None

        update_data = agent_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(agent, field, value)

        agent.updated_at = datetime.utcnow()
        return agent

    async def delete_agent(self, agent_id: str) -> bool:
        """删除智能体"""
        agent = await self.get_agent(agent_id)
        if not agent:
            return False

        self._agents.remove(agent)
        return True