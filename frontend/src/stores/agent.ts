import { defineStore } from "pinia";
import api from "@/utils/axios";
export interface Message {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: Date;
}

export interface Agent {
  id: string;
  name: string;
  description: string;
  type: string;
  model: string;
  config: Record<string, any>;
  created_at: Date;
}

export interface ChatSession {
  id: string;
  title: string;
  agent_id: string;
  messages: Message[];
  created_at: Date;
  updated_at: Date;
}

interface AgentStoreState {
  agents: Agent[];
  currentSession: ChatSession | null;
  isLoading: boolean;
  error: string | null;
}

export const useAgentStore = defineStore("agent", {
  state: (): AgentStoreState => ({
    agents: [],
    currentSession: null,
    isLoading: false,
    error: null,
  }),

  getters: {
    getAgentById: (state) => (id: string) => {
      return state.agents.find((agent) => agent.id === id);
    },

    getSessionMessages: (state) => {
      return state.currentSession?.messages || [];
    },
  },

  actions: {
    async fetchAgents() {
      this.isLoading = true;
      try {
        const response = await api.get("/agents/");
        console.log("智能体列表加载成功:", response);
        this.agents = response.data;
      } catch (error: any) {
        console.error("智能体列表加载失败:", error);
        if (error.response) {
          console.error(
            "错误响应:",
            error.response.status,
            error.response.data,
          );
        }
        this.error =
          error instanceof Error ? error.message : "Failed to fetch agents";
      } finally {
        this.isLoading = false;
      }
    },

    async createAgent(agent: Omit<Agent, "id" | "created_at">) {
      try {
        const response = await api.post("/agents/", agent); // 使用 api 实例
        const newAgent = response.data; // 从 response.data 获取数据
        this.agents.push(newAgent);
        return newAgent;
      } catch (error) {
        console.error("创建智能体失败:", error);
        this.error =
          error instanceof Error ? error.message : "Failed to create agent";
        throw error;
      }
    },

    async sendMessage(message: string) {
      if (!this.currentSession) return;

      const userMessage: Message = {
        id: Date.now().toString(),
        role: "user",
        content: message,
        timestamp: new Date(),
      };

      this.currentSession.messages.push(userMessage);

      try {
        // 检查是否启用RAG
        const hasKnowledgeBase = await this.checkKnowledgeBaseSupport(
          this.currentSession.agent_id,
        );

        let endpoint = `/chat/${this.currentSession.id}/message`;

        // 如果有知识库支持，使用RAG增强端点
        if (hasKnowledgeBase) {
          endpoint = `/chat/${this.currentSession.id}/message-with-rag`;
        }

        const response = await api.post(endpoint, { message }); // 使用 api 实例而不是 fetch
        const assistantMessage: Message = response.data; // 从 response.data 获取数据

        this.currentSession.messages.push(assistantMessage);
      } catch (error) {
        console.error("发送消息失败:", error);
        this.error =
          error instanceof Error ? error.message : "Failed to send message";
        // 移除用户消息
        this.currentSession.messages.pop();
        throw error;
      }
    },
    async checkKnowledgeBaseSupport(agentId: string): Promise<boolean> {
      // 检查智能体是否配置了知识库
      const agent = this.getAgentById(agentId);
      return (
        agent?.config?.knowledge_bases &&
        agent.config.knowledge_bases.length > 0
      );
    },

    async createNewSession(agentId: string, title?: string) {
      try {
        // 先在后端创建 session
        const response = await api.post("/chat/sessions", { agent_id: agentId });
        const session: ChatSession = response.data;

        // 更新当前 session
        this.currentSession = session;
        return session;
      } catch (error: any) {
        console.error("创建会话失败:", error);
        if (error.response) {
          console.error("错误响应:", error.response.status, error.response.data);
        }
        this.error = error instanceof Error ? error.message : "Failed to create session";
        throw error;
      }
    },
  },
});
