<template>
  <AuthGuard>
    <div class="settings-container page-container">
    <el-row :gutter="20">
      <!-- 左侧导航 -->
      <el-col :span="6">
        <el-card class="settings-nav">
          <div class="settings-nav-items">
            <div
              v-for="tab in navTabs"
              :key="tab.key"
              class="nav-item"
              :class="{ active: activeTab === tab.key }"
              @click="handleTabSelect(tab.key)"
            >
              <el-icon><component :is="tab.icon" /></el-icon>
              <span>{{ tab.label }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧内容 -->
      <el-col :span="18">
        <!-- 个人资料 -->
        <div v-show="activeTab === 'profile'" class="settings-content">
          <el-card>
            <template #header>
              <span>个人资料</span>
            </template>

            <el-form
              ref="profileFormRef"
              :model="profileForm"
              :rules="profileRules"
              label-width="100px"
            >
              <el-form-item label="用户名" prop="username">
                <el-input v-model="profileForm.username" />
              </el-form-item>

              <el-form-item label="邮箱" prop="email">
                <el-input v-model="profileForm.email" />
              </el-form-item>

              <el-form-item label="新密码">
                <el-input
                  v-model="profileForm.password"
                  type="password"
                  placeholder="留空则不修改"
                />
              </el-form-item>

              <el-form-item label="确认密码">
                <el-input
                  v-model="profileForm.confirmPassword"
                  type="password"
                  placeholder="请再次输入新密码"
                />
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="saveProfile">
                  保存修改
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>

        <!-- 知识库管理 -->
        <div v-show="activeTab === 'knowledge'" class="settings-content">
          <el-card>
            <template #header>
              <div class="card-header">
                <span>知识库管理</span>
                <el-button type="primary" @click="showUploadDialog = true">
                  <el-icon><Upload /></el-icon>
                  上传文档
                </el-button>
              </div>
            </template>

            <div class="knowledge-list">
              <el-table :data="knowledgeBases" style="width: 100%">
                <el-table-column prop="name" label="名称" />
                <el-table-column prop="document_count" label="文档数" width="100" />
                <el-table-column prop="created_at" label="创建时间" width="180">
                  <template #default="{ row }">
                    {{ formatTime(row.created_at) }}
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="200">
                  <template #default="{ row }">
                    <el-button type="primary" size="small" @click="manageKb(row)">
                      管理
                    </el-button>
                    <el-button type="danger" size="small" @click="deleteKb(row)">
                      删除
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>

              <el-empty v-if="!knowledgeBases.length" description="暂无知识库" />
            </div>
          </el-card>

          <!-- 知识库上传对话框 -->
          <el-dialog
            v-model="showUploadDialog"
            title="上传知识库文档"
            width="600px"
          >
            <el-form :model="uploadForm" label-width="100px">
              <el-form-item label="知识库">
                <el-select v-model="uploadForm.knowledge_base_id" placeholder="选择知识库">
                  <el-option
                    v-for="kb in knowledgeBases"
                    :key="kb.id"
                    :label="kb.name"
                    :value="kb.id"
                  />
                </el-select>
                <el-button
                  v-if="!knowledgeBases.length"
                  type="text"
                  @click="createKnowledgeBase"
                >
                  创建新知识库
                </el-button>
              </el-form-item>

              <el-form-item label="文档上传">
                <el-upload
                  class="upload-area"
                  drag
                  :auto-upload="false"
                  :on-change="handleFileChange"
                  :limit="10"
                  accept=".txt,.pdf,.doc,.docx,.md"
                >
                  <el-icon class="upload-icon"><Upload /></el-icon>
                  <div class="upload-text">
                    <em>点击或拖拽文件到此区域上传</em>
                    <div class="upload-hint">
                      支持单个文件不超过10MB，总共不超过100MB
                    </div>
                  </div>
                </el-upload>
              </el-form-item>
            </el-form>
            <template #footer>
              <el-button @click="showUploadDialog = false">取消</el-button>
              <el-button type="primary" @click="uploadDocuments">
                上传
              </el-button>
            </template>
          </el-dialog>
        </div>

        <!-- 偏好设置 -->
        <div v-show="activeTab === 'preferences'" class="settings-content">
          <el-card>
            <template #header>
              <span>偏好设置</span>
            </template>

            <el-form :model="preferencesForm" label-width="150px">
              <el-form-item label="默认模型">
                <el-select v-model="preferencesForm.default_model">
                  <el-option label="GPT-3.5" value="gpt-3.5-turbo" />
                  <el-option label="GPT-4" value="gpt-4" />
                  <el-option label="GPT-4 Turbo" value="gpt-4-turbo" />
                </el-select>
              </el-form-item>

              <el-form-item label="默认温度">
                <el-slider
                  v-model="preferencesForm.default_temperature"
                  :min="0"
                  :max="2"
                  :step="0.1"
                />
                <span class="temperature-value">{{ preferencesForm.default_temperature }}</span>
              </el-form-item>

              <el-form-item label="最大消息长度">
                <el-input-number
                  v-model="preferencesForm.max_messages"
                  :min="10"
                  :max="100"
                />
              </el-form-item>

              <el-form-item label="主题">
                <el-radio-group v-model="preferencesForm.theme">
                  <el-radio label="light">浅色</el-radio>
                  <el-radio label="dark">深色</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item label="自动保存对话">
                <el-switch v-model="preferencesForm.auto_save" />
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="savePreferences">
                  保存设置
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>

        <!-- API密钥 -->
        <div v-show="activeTab === 'api'" class="settings-content">
          <el-card>
            <template #header>
              <span>API密钥管理</span>
            </template>

            <el-alert
              title="请妥善保管您的API密钥，不要泄露给他人"
              type="warning"
              :closable="false"
              style="margin-bottom: 20px"
            />

            <el-form :model="apiForm" label-width="150px">
              <el-form-item label="OpenAI API Key">
                <el-input
                  v-model="apiForm.openai_key"
                  type="password"
                  placeholder="请输入您的OpenAI API密钥"
                >
                  <template #append>
                    <el-button @click="testApiKey('openai')">测试</el-button>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item label="Anthropic API Key">
                <el-input
                  v-model="apiForm.anthropic_key"
                  type="password"
                  placeholder="请输入您的Anthropic API密钥"
                >
                  <template #append>
                    <el-button @click="testApiKey('anthropic')">测试</el-button>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" @click="saveApiKeys">
                  保存密钥
                </el-button>
              </el-form-item>
            </el-form>
          </el-card>
        </div>
      </el-col>
    </el-row>
  </div>
  </AuthGuard>
</template>

<script setup lang="ts">
import { ref, onMounted, onActivated } from 'vue'
import { ElMessage } from 'element-plus'
import { User, Document, Setting, Key, Upload } from '@element-plus/icons-vue'
import axios from 'axios'

// 导航数据
const navTabs = [
  { key: 'profile', label: '个人资料', icon: 'User' },
  { key: 'knowledge', label: '知识库管理', icon: 'Document' },
  { key: 'preferences', label: '偏好设置', icon: 'Setting' },
  { key: 'api', label: 'API密钥', icon: 'Key' }
]

// 响应式数据
const activeTab = ref('profile')
const profileFormRef = ref()

const profileForm = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: ''
})

const profileRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    {
      validator: (rule: any, value: string, callback: Function) => {
        if (value !== profileForm.value.password) {
          callback(new Error('两次输入密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const preferencesForm = ref({
  default_model: 'gpt-3.5-turbo',
  default_temperature: 0.7,
  max_messages: 50,
  theme: 'light',
  auto_save: true
})

const apiForm = ref({
  openai_key: '',
  anthropic_key: ''
})

const knowledgeBases = ref<any[]>([])
const showUploadDialog = ref(false)
const uploadForm = ref({
  knowledge_base_id: '',
  files: [] as File[]
})

// 方法
const handleTabSelect = (tab: string) => {
  activeTab.value = tab
}

const formatTime = (date: string) => {
  return new Date(date).toLocaleString('zh-CN')
}

const saveProfile = async () => {
  if (!profileFormRef.value) return

  await profileFormRef.value.validate(async (valid: boolean) => {
    if (valid) {
      try {
        // 这里调用更新用户信息的API
        await axios.put('/api/auth/me', profileForm.value)
        ElMessage.success('个人资料更新成功')
      } catch (error) {
        ElMessage.error('更新失败：' + error)
      }
    }
  })
}

const savePreferences = () => {
  // 保存偏好设置到本地存储
  localStorage.setItem('preferences', JSON.stringify(preferencesForm.value))
  ElMessage.success('偏好设置已保存')
}

const saveApiKeys = () => {
  // 保存API密钥到后端
  localStorage.setItem('api_keys', JSON.stringify(apiForm.value))
  ElMessage.success('API密钥已保存')
}

const testApiKey = async (provider: string) => {
  try {
    const key = provider === 'openai' ? apiForm.value.openai_key : apiForm.value.anthropic_key
    if (!key) {
      ElMessage.warning('请先输入API密钥')
      return
    }

    // 这里调用测试API的接口
    await axios.post('/api/auth/test-key', { provider, key })
    ElMessage.success(`${provider} API密钥测试成功`)
  } catch (error) {
    ElMessage.error(`${provider} API密钥测试失败：` + error)
  }
}

const loadKnowledgeBases = async () => {
  try {
    const response = await axios.get('/knowledge-bases')
    knowledgeBases.value = response.data
  } catch (error) {
    console.error('加载知识库失败:', error)
  }
}

const createKnowledgeBase = () => {
  // 跳转到知识库创建页面
  ElMessage.info('请先创建知识库后再上传文档')
}

const handleFileChange = (file: any) => {
  uploadForm.value.files = file.raw ? [file.raw] : []
}

const uploadDocuments = async () => {
  if (!uploadForm.value.knowledge_base_id) {
    ElMessage.warning('请选择知识库')
    return
  }

  if (!uploadForm.value.files.length) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  const formData = new FormData()
  formData.append('knowledge_base_id', uploadForm.value.knowledge_base_id)
  uploadForm.value.files.forEach(file => {
    formData.append('files', file)
  })

  try {
    await axios.post('/knowledge-bases/documents', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    ElMessage.success('文档上传成功')
    showUploadDialog.value = false
    uploadForm.value = {
      knowledge_base_id: '',
      files: []
    }
    loadKnowledgeBases()
  } catch (error) {
    ElMessage.error('上传失败：' + error)
  }
}

const manageKb = (kb: any) => {
  ElMessage.info('知识库管理功能开发中...')
}

const deleteKb = async (kb: any) => {
  try {
    await axios.delete(`/knowledge-bases/${kb.id}`)
    ElMessage.success('删除成功')
    loadKnowledgeBases()
  } catch (error) {
    ElMessage.error('删除失败：' + error)
  }
}

// 加载保存的偏好设置
const loadPreferences = () => {
  const saved = localStorage.getItem('preferences')
  if (saved) {
    preferencesForm.value = { ...preferencesForm.value, ...JSON.parse(saved) }
  }

  const apiKeys = localStorage.getItem('api_keys')
  if (apiKeys) {
    apiForm.value = { ...apiForm.value, ...JSON.parse(apiKeys) }
  }
}

onMounted(() => {
  loadKnowledgeBases()
  loadPreferences()
})

onActivated(() => {
  // 组件被激活时（从缓存中恢复）重新加载数据
  loadKnowledgeBases()
  loadPreferences()
})
</script>

<style scoped>
.settings-container {
  height: calc(100vh - 64px);
  padding: 24px;
  background: var(--bg-primary);
  overflow-y: auto;
}

.settings-nav {
  height: calc(100vh - 88px);
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}

.settings-content {
  animation: fadeIn 0.3s ease-out;
  height: calc(100vh - 88px);
  overflow-y: auto;
  padding-right: 8px;
}

.settings-content::-webkit-scrollbar {
  width: 6px;
}

.settings-content::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: 3px;
}

.settings-content::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.settings-content::-webkit-scrollbar-thumb:hover {
  background: var(--border-hover);
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.temperature-value {
  margin-left: 12px;
  color: var(--primary-color);
  font-weight: 500;
}

.upload-area {
  border: 2px dashed var(--border-color);
  border-radius: var(--radius-lg);
  cursor: pointer;
  background: var(--bg-secondary);
  transition: all var(--transition-fast);
}

.upload-area:hover {
  border-color: var(--primary-color);
  background: var(--bg-hover);
}

.upload-icon {
  font-size: 48px;
  color: var(--primary-color);
  margin-bottom: 16px;
}

.upload-text {
  text-align: center;
  color: var(--text-primary);
}

.upload-hint {
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 8px;
}

.knowledge-list {
  margin-top: 20px;
}

/* 侧边导航样式 */
.settings-nav {
  padding: 16px 0;
}

.settings-nav-items {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  margin: 4px 12px;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
  color: var(--text-secondary);
  font-size: 15px;
  font-weight: 500;
}

.nav-item:hover {
  background: var(--bg-hover);
  color: var(--primary-color);
  transform: translateX(4px);
}

.nav-item.active {
  background: var(--primary-gradient);
  color: white;
}

.nav-item.active .el-icon {
  color: white;
}

.nav-item .el-icon {
  font-size: 18px;
}

:deep(.el-icon) {
  font-size: 18px;
  margin-right: 8px;
}

/* Form样式优化 */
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

:deep(.el-radio__label) {
  color: var(--text-primary);
}

:deep(.el-switch__label) {
  color: var(--text-primary);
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

:deep(.el-table) {
  background: var(--bg-card);
}

:deep(.el-table th) {
  background: var(--bg-secondary);
  color: var(--text-primary);
  font-weight: 600;
}

:deep(.el-table td) {
  color: var(--text-primary);
}

:deep(.el-table::before) {
  background: var(--border-color);
}

:deep(.el-alert) {
  background: var(--bg-secondary);
  border-left: 4px solid var(--warning-color);
  color: var(--text-primary);
}

:deep(.el-upload) {
  width: 100%;
}

:deep(.el-upload-dragger) {
  background: var(--bg-secondary);
  border: 1px dashed var(--border-color);
  border-radius: var(--radius-lg);
}

:deep(.el-upload-dragger:hover) {
  border-color: var(--primary-color);
}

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

:deep(.el-divider) {
  border-color: var(--border-color);
  margin: 20px 0;
}

:deep(.el-empty) {
  padding: 60px 0;
}

:deep(.el-empty__description) {
  color: var(--text-tertiary);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .settings-container {
    padding: 16px;
    height: calc(100vh - 64px);
  }

  .settings-nav {
    height: auto;
    margin-bottom: 16px;
  }

  .settings-content {
    height: auto;
  }

  .page-header {
    flex-direction: column;
    gap: 16px;
    text-align: center;
  }

  :deep(.el-form-item__label) {
    width: 100% !important;
    text-align: left;
    margin-bottom: 8px;
  }
}

@media (max-width: 480px) {
  .settings-container {
    padding: 12px;
  }

  :deep(.el-form-item__label) {
    font-size: 14px;
  }

  :deep(.el-input__inner),
  :deep(.el-textarea__inner) {
    font-size: 14px;
  }
}
</style>