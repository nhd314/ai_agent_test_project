<template>
  <div class="chat-container">
    <el-row :gutter="24">
      <!-- 左侧会话列表 -->
      <el-col :span="6">
        <div class="sidebar sessions-sidebar">
          <div class="sidebar-header">
            <h3 class="sidebar-title">会话列表</h3>
            <el-button
              type="primary"
              size="small"
              @click="createNewSession"
              class="new-chat-btn"
            >
              <el-icon><Plus /></el-icon>
              新建
            </el-button>
          </div>
          <div class="sessions-list">
            <el-empty v-if="!sessions?.length" description="暂无会话" />
            <div v-else>
              <div
                v-for="session in sessions"
                :key="session.id"
                class="session-item"
                :class="{ active: currentSession?.id === session.id }"
                @click="loadSession(session)"
              >
                <div class="session-content">
                  <div class="session-title">{{ session.title }}</div>
                  <div class="session-time">
                    {{ formatTime(session.updated_at) }}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </el-col>

      <!-- 右侧聊天区域 -->
      <el-col :span="18">
        <div class="chat-main">
          <div class="chat-header">
            <div class="chat-info">
              <h2 class="chat-title">
                {{ currentSession?.title || "新对话" }}
              </h2>
              <div class="agent-selector" v-if="agents?.length">
                <el-select
                  v-model="selectedAgentId"
                  placeholder="选择智能体"
                  @change="changeAgent"
                  class="agent-select"
                >
                  <el-option
                    v-for="agent in agents"
                    :key="agent.id"
                    :label="agent.name"
                    :value="agent.id"
                  />
                </el-select>
              </div>
            </div>
          </div>

          <div class="messages-container" ref="messagesContainer">
            <div
              v-for="message in messages"
              :key="message.id"
              class="message"
              :class="message.role"
            >
              <div class="message-avatar">
                <el-icon v-if="message.role === 'user'"><User /></el-icon>
                <el-icon v-else><UserFilled /></el-icon>
              </div>
              <div class="message-content">
                <div class="message-text">{{ message.content }}</div>
                <div class="message-time">
                  {{ formatTime(message.timestamp) }}
                </div>
              </div>
            </div>

            <div v-if="isLoading" class="typing-indicator">
              <div class="typing-avatar">
                <el-icon class="UserFilled-icon"><UserFilled /></el-icon>
              </div>
              <div class="typing-content">
                <div class="typing-text">AI 正在思考...</div>
                <div class="typing-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          </div>

          <div class="input-area">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="3"
              placeholder="输入您的问题..."
              @keyup.enter.ctrl="sendMessage"
              :disabled="isLoading"
              class="message-input"
            />
            <el-button
              type="primary"
              @click="sendMessage"
              :loading="isLoading"
              class="send-btn"
            >
              <el-icon v-if="!isLoading"><Promotion /></el-icon>
              发送
            </el-button>
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, onActivated } from "vue";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { Plus, User, UserFilled, Promotion } from "@element-plus/icons-vue";
import { useAgentStore, type ChatSession } from "@/stores/agent";
import { storeToRefs } from "pinia";
import api from "@/utils/axios";
import AuthGuard from "@/components/AuthGuard.vue";
import { onErrorCaptured } from 'vue';


const router = useRouter();

const agentStore = useAgentStore();
const { agents, currentSession, messages, isLoading } = storeToRefs(agentStore);

// 响应式数据
const sessions = ref<ChatSession[]>([]);
const selectedAgentId = ref("");
const inputMessage = ref("");

// 组件创建时立即检查认证状态
const checkAuthAndLoad = () => {
  const token = localStorage.getItem("token");
  if (token) {
    console.log("Token 存在，开始加载数据");
    agentStore.fetchAgents();
    loadAgents()
    loadSessions();
  } else {
    console.log("没有 token，跳转到登录页");
    router.push("/login");
  }
};

const messagesContainer = ref<HTMLElement>();

// 方法
const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    }
  });
};

const formatTime = (date: Date | string) => {
  const d = new Date(date);
  return d.toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit" });
};

const sendMessage = async () => {
  if (!inputMessage.value.trim() || !selectedAgentId.value) {
    ElMessage.warning("请选择智能体并输入内容");
    return;
  }

  // 如果没有当前会话或者当前会话的 agent_id 不匹配，创建新会话
  if (!currentSession.value || currentSession.value.agent_id !== selectedAgentId.value) {
    try {
      await agentStore.createNewSession(selectedAgentId.value);
    } catch (error) {
      ElMessage.error("创建会话失败：" + error);
      return;
    }
  }

  try {
    await agentStore.sendMessage(inputMessage.value);
    inputMessage.value = "";
    scrollToBottom();
  } catch (error) {
    ElMessage.error("发送失败：" + error);
  }
};

const changeAgent = (agentId: string) => {
  if (currentSession.value) {
    agentStore.currentSession = null;
    createNewSession();
  }
};

const createNewSession = async () => {
  if (!selectedAgentId.value) {
    ElMessage.warning("请先选择智能体");
    return;
  }
  try {
    await agentStore.createNewSession(selectedAgentId.value);
    scrollToBottom();
  } catch (error) {
    ElMessage.error("创建会话失败：" + error);
  }
};

const loadAgents = async () => {
  try {
    const response = await api.get("/agents/");
    // 更新store中的agents
    if (agentStore) {
      agentStore.agents = response;
    }
    console.log(response);
  } catch (error) {
    console.error("加载智能体失败:", error);
  }
};
const loadSession = (session: ChatSession) => {
  agentStore.currentSession = session;
  selectedAgentId.value = session.agent_id;
  scrollToBottom();
};

onMounted(() => {
  console.log("ChatView onMounted 执行");
  checkAuthAndLoad();
});

onActivated(() => {
  // 组件被激活时（从缓存中恢复）重新加载数据
  agentStore.fetchAgents();
  checkAuthAndLoad();
});

onErrorCaptured((error) => {
  console.error('ChatView 捕获到错误:', error);
  return false; // 不阻止错误冒泡
});

const loadSessions = async () => {
  try {
    const response = await api.get("/chat/sessions");
    sessions.value = response
    console.log("会话加载成功:", response);
  } catch (error: any) {
    console.error("加载会话失败:", error);
    if (error.response) {
      console.error("错误响应:", error.response.status, error.response.data);
    }
  }
};
</script>

<style scoped>
.chat-container {
  height: calc(100vh - 64px);
  padding: 24px;
  background: var(--bg-primary);
}

/* 侧边栏样式 */
.sidebar {
  height: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-md);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sidebar-title {
  margin: 0;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
}

.new-chat-btn {
  background: var(--primary-gradient);
  border: none;
  color: white;
  transition: all var(--transition-fast);
}

.new-chat-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.sessions-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.session-item {
  padding: 12px 16px;
  margin-bottom: 8px;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  background: var(--bg-secondary);
  border: 1px solid transparent;
}

.session-item:hover {
  background: var(--bg-hover);
  transform: translateX(4px);
}

.session-item.active {
  background: rgba(59, 130, 246, 0.2);
  border-color: var(--primary-color);
}

.session-content {
  flex: 1;
  min-width: 0;
}

.session-title {
  font-weight: 500;
  margin-bottom: 4px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-time {
  font-size: 12px;
  color: var(--text-muted);
}

/* 聊天主区域样式 */
.chat-main {
  height: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-md);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.chat-header {
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

.chat-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.chat-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
}

.agent-selector {
  width: 200px;
}

.agent-select {
  width: 100%;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.message {
  display: flex;
  gap: 12px;
  animation: fadeInUp 0.3s ease-out;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: var(--shadow-md);
}

.message.user .message-avatar {
  background: var(--primary-gradient);
  color: white;
}

.message:not(.user) .message-avatar {
  background: var(--bg-secondary);
  color: var(--primary-color);
}

.message-content {
  max-width: 70%;
}

.message.user .message-content {
  text-align: right;
}

.message-text {
  padding: 12px 16px;
  border-radius: var(--radius-lg);
  background: var(--bg-secondary);
  line-height: 1.6;
  color: var(--text-primary);
  position: relative;
}

.message.user .message-text {
  background: var(--primary-gradient);
  color: white;
}

.message-time {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* 打字指示器样式 */
.typing-indicator {
  display: flex;
  gap: 12px;
  align-items: center;
  animation: fadeIn 0.3s ease-out;
}

.typing-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: var(--bg-secondary);
  color: var(--primary-color);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.typing-content {
  display: flex;
  align-items: center;
  gap: 8px;
}

.typing-text {
  color: var(--text-secondary);
  font-size: 14px;
}

.typing-dots {
  display: flex;
  gap: 4px;
}

.typing-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background-color: var(--text-tertiary);
  animation: typing 1.4s infinite;
}

.typing-dots span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-dots span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%,
  60%,
  100% {
    transform: translateY(0);
    opacity: 0.3;
  }
  30% {
    transform: translateY(-10px);
    opacity: 1;
  }
}

/* 输入区域样式 */
.input-area {
  padding: 20px 24px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-secondary);
  display: flex;
  gap: 12px;
}

.message-input {
  flex: 1;
}

.message-input :deep(.el-textarea__inner) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  color: var(--text-primary);
  resize: none;
  transition: all var(--transition-fast);
}

.message-input :deep(.el-textarea__inner:focus) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.send-btn {
  background: var(--primary-gradient);
  border: none;
  color: white;
  height: 40px;
  width: 80px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  transition: all var(--transition-fast);
}

.send-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.send-btn:active {
  transform: translateY(0);
}

/* 滚动条美化 */
.sessions-list::-webkit-scrollbar,
.messages-container::-webkit-scrollbar {
  width: 6px;
}

.sessions-list::-webkit-scrollbar-track,
.messages-container::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: 3px;
}

.sessions-list::-webkit-scrollbar-thumb,
.messages-container::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.sessions-list::-webkit-scrollbar-thumb:hover,
.messages-container::-webkit-scrollbar-thumb:hover {
  background: var(--border-hover);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-container {
    padding: 12px;
    height: calc(100vh - 64px);
  }

  .sessions-sidebar {
    display: none;
  }

  .chat-main {
    margin-left: 0;
  }

  .input-area {
    flex-direction: column;
    gap: 12px;
  }

  .send-btn {
    width: 100%;
    height: auto;
    padding: 0 16px;
  }
}

@media (max-width: 480px) {
  .chat-header {
    padding: 16px;
  }

  .messages-container {
    padding: 16px;
  }

  .input-area {
    padding: 16px;
  }
}
</style>
