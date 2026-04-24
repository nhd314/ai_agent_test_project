<template>
  <AuthGuard>
    <div class="agents-container">
      <div class="page-header">
        <h1>智能体管理</h1>
        <el-button type="primary" @click="showCreateDialog = true">
          <el-icon><Plus /></el-icon>
          创建智能体
        </el-button>
      </div>

      <div v-if="loading" class="loading-container">
        <el-loading-spinner>加载中...</el-loading-spinner>
      </div>
      <div v-else class="agents-grid">
        <el-card
          v-for="agent in agents"
          :key="agent.id"
          class="agent-card"
          shadow="hover"
        >
          <template #header>
            <div class="agent-header">
              <el-tag :type="getAgentTypeTag(agent.type)">{{
                agent.type
              }}</el-tag>
              <span class="agent-name">{{ agent.name }}</span>
            </div>
          </template>

          <div class="agent-content">
            <p class="agent-description">{{ agent.description }}</p>

            <div class="agent-model">
              <el-icon><Cpu /></el-icon>
              <span>{{ agent.model }}</span>
            </div>

            <div class="agent-config">
              <div class="config-item">
                <span class="config-label">系统角色：</span>
                <span class="config-value">{{
                  agent.config.system_role || "未设置"
                }}</span>
              </div>
              <div class="config-item">
                <span class="config-label">温度：</span>
                <span class="config-value">{{
                  agent.config.temperature ?? 0.7
                }}</span>
              </div>
            </div>

            <div class="agent-actions">
              <el-button
                type="primary"
                size="small"
                @click="selectAgent(agent)"
              >
                使用
              </el-button>
              <el-button type="info" size="small" @click="editAgent(agent)">
                编辑
              </el-button>
              <el-button type="danger" size="small" @click="deleteAgent(agent)">
                删除
              </el-button>
            </div>
          </div>
        </el-card>

        <el-empty
          v-if="!agents?.length"
          description="暂无智能体，点击上方按钮创建"
        />
      </div>
    </div>

    <!-- 创建/编辑智能体对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingAgent ? '编辑智能体' : '创建智能体'"
      width="600px"
      @close="resetForm"
    >
      <el-form
        ref="agentFormRef"
        :model="agentForm"
        :rules="agentRules"
        label-width="100px"
      >
        <el-form-item label="智能体名称" prop="name">
          <el-input v-model="agentForm.name" placeholder="请输入智能体名称" />
        </el-form-item>

        <el-form-item label="类型" prop="type">
          <el-select v-model="agentForm.type" placeholder="请选择智能体类型">
            <el-option label="助手" value="assistant" />
            <el-option label="专家" value="expert" />
            <el-option label="分析师" value="analyst" />
            <el-option label="翻译" value="translator" />
            <el-option label="客服" value="customer_service" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="agentForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入智能体描述"
          />
        </el-form-item>

        <el-form-item label="模型" prop="model">
          <el-select v-model="agentForm.model" placeholder="请选择模型">
            <el-option label="GPT-3.5" value="gpt-3.5-turbo" />
            <el-option label="GPT-4" value="gpt-4" />
            <el-option label="GPT-4 Turbo" value="gpt-4-turbo" />
            <el-option label="Claude 3" value="claude-3" />
          </el-select>
        </el-form-item>

        <el-divider>高级配置</el-divider>

        <el-form-item label="系统角色">
          <el-input
            v-model="agentForm.config.system_role"
            type="textarea"
            :rows="3"
            placeholder="定义AI的角色和行为"
          />
        </el-form-item>

        <el-form-item label="温度">
          <el-slider
            v-model="agentForm.config.temperature"
            :min="0"
            :max="2"
            :step="0.1"
          />
          <span class="temperature-value">{{
            agentForm.config.temperature
          }}</span>
        </el-form-item>

        <el-form-item label="最大长度">
          <el-input-number
            v-model="agentForm.config.max_tokens"
            :min="100"
            :max="4096"
          />
        </el-form-item>

        <el-form-item label="知识库">
          <el-select
            v-model="agentForm.config.knowledge_bases"
            multiple
            placeholder="选择关联知识库"
          >
            <el-option
              v-for="kb in knowledgeBases"
              :key="kb.id"
              :label="kb.name"
              :value="kb.id"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button
          @click="
            showCreateDialog = false;
            resetForm();
          "
          >取消</el-button
        >
        <el-button type="primary" @click="saveAgent">
          {{ editingAgent ? "更新" : "创建" }}
        </el-button>
      </template>
    </el-dialog>
  </AuthGuard>
</template>

<script setup lang="ts">
import { ref, onMounted, onActivated } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { Plus, Cpu } from "@element-plus/icons-vue";
import { useAgentStore } from "@/stores/agent";
import { storeToRefs } from "pinia";
import axios from "axios";
import api from "@/utils/axios";
import AuthGuard from "@/components/AuthGuard.vue";

const agentStore = useAgentStore();
const { agents } = storeToRefs(agentStore);

// 响应式数据
const showCreateDialog = ref(false);
const editingAgent = ref<any>(null);
const agentFormRef = ref();
const knowledgeBases = ref<any[]>([]);
const loading = ref(false);

// 组件创建时立即检查认证状态并加载数据
const checkAuthAndLoad = () => {
  const token = localStorage.getItem("token");
  if (token) {
    console.log("Token 存在，开始加载数据");
    loading.value = true;
    loadAgents();
    loadKnowledgeBases();
    setTimeout(() => {
      loading.value = false;
    }, 1000); // 模拟加载延迟
  } else {
    console.log("没有 token，跳转到登录页");
    window.location.href = "/login";
  }
};

const agentForm = ref({
  name: "",
  type: "assistant",
  description: "",
  model: "gpt-3.5-turbo",
  config: {
    system_role: "",
    temperature: 0.7,
    max_tokens: 2000,
    knowledge_bases: [],
  },
});

const agentRules = {
  name: [
    { required: true, message: "请输入智能体名称", trigger: "blur" },
    { min: 2, max: 20, message: "长度在 2 到 20 个字符", trigger: "blur" },
  ],
  type: [{ required: true, message: "请选择智能体类型", trigger: "change" }],
  description: [
    { required: true, message: "请输入智能体描述", trigger: "blur" },
    { min: 10, max: 200, message: "长度在 10 到 200 个字符", trigger: "blur" },
  ],
  model: [{ required: true, message: "请选择模型", trigger: "change" }],
};

// 方法
const getAgentTypeTag = (type: string) => {
  const typeMap: Record<string, string> = {
    assistant: "",
    expert: "success",
    analyst: "warning",
    translator: "info",
    customer_service: "danger",
    custom: "",
  };
  return typeMap[type] || "";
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

const resetForm = () => {
  agentForm.value = {
    name: "",
    type: "assistant",
    description: "",
    model: "gpt-3.5-turbo",
    config: {
      system_role: "",
      temperature: 0.7,
      max_tokens: 2000,
      knowledge_bases: [],
    },
  };
  editingAgent.value = null;
};

const saveAgent = async () => {
  if (!agentFormRef.value) return;

  await agentFormRef.value.validate(async (valid: boolean) => {
    if (valid) {
      try {
        if (editingAgent.value) {
          await agentStore.updateAgent(editingAgent.value.id, agentForm.value);
          ElMessage.success("智能体更新成功");
        } else {
          await agentStore.createAgent(agentForm.value);
          ElMessage.success("智能体创建成功");
        }
        showCreateDialog.value = false;
        resetForm();
      } catch (error) {
        ElMessage.error("操作失败：" + error);
      }
    }
  });
};

const editAgent = (agent: any) => {
  editingAgent.value = agent;
  agentForm.value = {
    name: agent.name,
    type: agent.type,
    description: agent.description,
    model: agent.model,
    config: { ...agent.config },
  };
  showCreateDialog.value = true;
};

const deleteAgent = async (agent: any) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除智能体 "${agent.name}" 吗？此操作不可恢复。`,
      "确认删除",
      {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
      },
    );

    await agentStore.deleteAgent(agent.id);
    ElMessage.success("删除成功");
  } catch (error) {
    if (error !== "cancel") {
      ElMessage.error("删除失败：" + error);
    }
  }
};

const selectAgent = (agent: any) => {
  // 导航到聊天页面并选择该智能体
  agentStore.createNewSession(agent.id);
  // 这里可以添加路由跳转逻辑
};

const loadKnowledgeBases = async () => {
  try {
    const response = await api.get("/knowledge-bases/");
    knowledgeBases.value = response
  } catch (error) {
    console.error("加载知识库失败:", error);
  }
};

onMounted(() => {
  checkAuthAndLoad();
});

onActivated(() => {
  // 组件被激活时（从缓存中恢复）重新加载数据
  checkAuthAndLoad();
});
</script>

<style scoped>
.agents-container {
  height: calc(100vh - 64px);
  padding: 24px;
  background: var(--bg-primary);
  overflow-y: auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 20px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-md);
}

.page-header h1 {
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.agents-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.agent-card {
  height: 100%;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-fast);
  overflow: hidden;
}

.agent-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
  border-color: var(--primary-color);
}

.agent-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.agent-name {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
}

.agent-description {
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.agent-model {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
  padding: 8px 12px;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-secondary);
}

.agent-model .el-icon {
  color: var(--primary-color);
}

.agent-config {
  margin-bottom: 20px;
}

.config-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  font-size: 14px;
}

.config-label {
  color: var(--text-tertiary);
  min-width: 80px;
}

.config-value {
  color: var(--text-primary);
  font-weight: 500;
}

.temperature-value {
  margin-left: 12px;
  color: var(--primary-color);
  font-weight: 500;
}

.agent-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.agent-actions .el-button {
  transition: all var(--transition-fast);
}

.agent-actions .el-button:hover {
  transform: translateY(-1px);
}

/* Dialog样式优化 */
:deep(.el-dialog) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
}

:deep(.el-dialog__header) {
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

:deep(.el-dialog__title) {
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
}

:deep(.el-dialog__body) {
  padding: 24px;
}

:deep(.el-form-item__label) {
  color: var(--text-primary);
  font-weight: 500;
}

:deep(.el-input__inner) {
  background: var(--bg-secondary);
  border-color: var(--border-color);
  color: var(--text-primary);
}

:deep(.el-textarea__inner) {
  background: var(--bg-secondary);
  border-color: var(--border-color);
  color: var(--text-primary);
}

:deep(.el-select .el-input__inner) {
  background: var(--bg-secondary);
}

:deep(.el-slider__runway) {
  background: var(--bg-tertiary);
}

:deep(.el-slider__bar) {
  background: var(--primary-color);
}

:deep(.el-slider__button) {
  background: var(--primary-color);
  border: 2px solid var(--bg-card);
}

:deep(.el-button--primary) {
  background: var(--primary-gradient);
  border: none;
  color: white;
  transition: all var(--transition-fast);
}

:deep(.el-button--primary:hover) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

:deep(.el-divider) {
  border-color: var(--border-color);
  margin: 20px 0;
}

:deep(.el-card) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
}

:deep(.el-card__header) {
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  padding: 16px 20px;
}

:deep(.el-empty) {
  padding: 60px 0;
}

:deep(.el-empty__description) {
  color: var(--text-tertiary);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .agents-container {
    padding: 16px;
    height: calc(100vh - 64px);
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  .agents-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  :deep(.el-dialog) {
    width: 90% !important;
    margin: 0 auto 5% !important;
  }
}

@media (max-width: 480px) {
  .agents-container {
    padding: 12px;
  }

  .agent-actions {
    flex-direction: column;
  }

  .agent-actions .el-button {
    width: 100%;
  }
}
</style>
