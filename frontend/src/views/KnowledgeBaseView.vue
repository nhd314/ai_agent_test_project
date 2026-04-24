<template>
  <AuthGuard>
    <div class="knowledge-base-container page-container">
    <!-- 背景装饰 -->
    <div class="bg-decoration"></div>

    <div class="content-wrapper">
      <div class="page-header">
        <h1 class="page-title">知识库管理</h1>
        <p class="page-description">管理和组织您的知识库资源</p>
      </div>

      <el-row :gutter="24">
        <!-- 左侧知识库列表 -->
        <el-col :span="8">
          <div class="sidebar knowledge-sidebar">
            <div class="sidebar-header">
              <h3 class="sidebar-title">知识库列表</h3>
              <div class="header-actions">
                <el-button type="primary" size="small" @click="showUploadDialog = true" class="action-btn">
                  <el-icon><Upload /></el-icon>
                  上传
                </el-button>
                <el-button type="success" size="small" @click="showCreateDialog = true" class="action-btn">
                  <el-icon><Plus /></el-icon>
                  新建
                </el-button>
              </div>
            </div>
            <div class="knowledge-list">
              <el-empty v-if="!knowledgeBases?.length" description="暂无知识库" />
              <div v-else>
                <div
                  v-for="kb in knowledgeBases"
                  :key="kb.id"
                  class="knowledge-item"
                  :class="{ active: selectedKb?.id === kb.id }"
                  @click="selectKnowledgeBase(kb)"
                >
                  <div class="kb-header">
                    <div class="kb-icon-wrapper">
                      <el-icon class="kb-icon"><Document /></el-icon>
                    </div>
                    <div class="kb-info">
                      <div class="kb-title">{{ kb.name }}</div>
                      <div class="kb-meta">{{ kb.document_count || 0 }} 个文档</div>
                    </div>
                    <el-dropdown trigger="click" @command="(command) => handleKbAction(command, kb)" class="kb-actions">
                      <el-icon class="more-icon"><MoreFilled /></el-icon>
                      <template #dropdown>
                        <el-dropdown-menu>
                          <el-dropdown-item command="edit">编辑</el-dropdown-item>
                          <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
                        </el-dropdown-menu>
                      </template>
                    </el-dropdown>
                  </div>
                  <div class="kb-footer">
                    <div class="kb-stats">
                      <span class="stat-item">
                        <el-icon><Calendar /></el-icon>
                        {{ formatDate(kb.created_at) }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </el-col>

        <!-- 右侧知识库详情 -->
        <el-col :span="16">
          <div class="main-content" v-if="selectedKb">
            <div class="detail-header">
              <div class="detail-info">
                <h2 class="detail-title">{{ selectedKb.name }}</h2>
                <p class="detail-description">{{ selectedKb.description || '暂无描述' }}</p>
              </div>
              <el-button type="primary" @click="showUploadDialog = true" class="upload-btn">
                <el-icon><Upload /></el-icon>
                添加文档
              </el-button>
            </div>

            <div class="detail-content">
              <el-tabs v-model="activeTab" class="modern-tabs">
                <el-tab-pane label="文档列表" name="documents">
                  <div class="document-list">
                    <el-empty v-if="!documents?.length" description="暂无文档" />
                    <div v-else>
                      <el-table :data="documents" style="width: 100%" stripe class="modern-table">
                        <el-table-column prop="filename" label="文档名称" min-width="200">
                          <template #default="{ row }">
                            <div class="document-name">
                              <el-icon><Document /></el-icon>
                              <span>{{ row.filename }}</span>
                            </div>
                          </template>
                        </el-table-column>
                        <el-table-column prop="file_type" label="类型" width="100">
                          <template #default="{ row }">
                            <el-tag :type="getDocumentTypeTag(row.file_type)" size="small">
                              {{ row.file_type }}
                            </el-tag>
                          </template>
                        </el-table-column>
                        <el-table-column prop="file_size" label="大小" width="100">
                          <template #default="{ row }">
                            {{ formatFileSize(row.file_size) }}
                          </template>
                        </el-table-column>
                        <el-table-column prop="created_at" label="上传时间" width="180">
                          <template #default="{ row }">
                            {{ formatDate(row.created_at) }}
                          </template>
                        </el-table-column>
                        <el-table-column label="操作" width="150" fixed="right">
                          <template #default="{ row }">
                            <el-button size="small" @click="viewDocument(row)" class="action-btn">查看</el-button>
                            <el-button size="small" type="danger" @click="deleteDocument(row)" class="action-btn danger">删除</el-button>
                          </template>
                        </el-table-column>
                      </el-table>
                    </div>
                  </div>
                </el-tab-pane>

                <el-tab-pane label="知识统计" name="stats">
                  <div class="stats-container">
                    <el-row :gutter="20">
                      <el-col :span="12">
                        <div class="stat-card">
                          <div class="stat-icon">
                            <el-icon><Document /></el-icon>
                          </div>
                          <div class="stat-content">
                            <div class="stat-number">{{ selectedKb.document_count || 0 }}</div>
                            <div class="stat-label">文档总数</div>
                          </div>
                        </div>
                      </el-col>
                      <el-col :span="12">
                        <div class="stat-card">
                          <div class="stat-icon">
                            <el-icon><EditPen /></el-icon>
                          </div>
                          <div class="stat-content">
                            <div class="stat-number">{{ selectedKb.word_count || 0 }}</div>
                            <div class="stat-label">总字数</div>
                          </div>
                        </div>
                      </el-col>
                    </el-row>
                    <div class="chart-container">
                      <el-card>
                        <div style="height: 300px; display: flex; align-items: center; justify-content: center; color: var(--text-muted);">
                          <div class="chart-placeholder">
                            <el-icon size="48"><DataLine /></el-icon>
                            <p>文档类型分布图表（待实现）</p>
                          </div>
                        </div>
                      </el-card>
                    </div>
                  </div>
                </el-tab-pane>
              </el-tabs>
            </div>
          </div>

          <div class="empty-state" v-else>
            <el-empty description="请选择一个知识库">
              <el-button type="primary" @click="showCreateDialog = true">创建新知识库</el-button>
            </el-empty>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 上传对话框 -->
    <el-dialog
      v-model="showUploadDialog"
      title="上传文档"
      width="500px"
      class="modern-dialog"
    >
      <el-form :model="uploadForm" label-width="100px">
        <el-form-item label="选择知识库">
          <el-select v-model="uploadForm.knowledge_base_id" placeholder="请选择知识库" class="modern-select">
            <el-option
              v-for="kb in knowledgeBases"
              :key="kb.id"
              :label="kb.name"
              :value="kb.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="文件上传">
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
              <div class="upload-hint">支持 txt、pdf、doc、docx、md 格式，单个文件不超过 10MB</div>
            </div>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="uploadDocument">上传</el-button>
      </template>
    </el-dialog>

    <!-- 创建知识库对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      title="创建知识库"
      width="500px"
      class="modern-dialog"
    >
      <el-form :model="createForm" :rules="rules" ref="createFormRef" label-width="100px">
        <el-form-item label="知识库名称" prop="name">
          <el-input v-model="createForm.name" placeholder="请输入知识库名称" class="modern-input" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入知识库描述（可选）"
            class="modern-input"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createKnowledgeBase">创建</el-button>
      </template>
    </el-dialog>
  </div>
  </AuthGuard>
</template>

<script setup lang="ts">
import { ref, onMounted, onActivated } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Upload,
  Document,
  Plus,
  MoreFilled,
  Calendar,
  EditPen,
  DataLine
} from '@element-plus/icons-vue'
import api from '@/utils/axios'
import AuthGuard from '@/components/AuthGuard.vue'

const router = useRouter()

// 响应式数据
const knowledgeBases = ref<any[]>([])
const selectedKb = ref<any>(null)
const documents = ref<any[]>([])
const showUploadDialog = ref(false)
const showCreateDialog = ref(false)
const activeTab = ref('documents')

const uploadForm = ref({
  knowledge_base_id: '',
  files: [] as File[]
})

const createForm = ref({
  name: '',
  description: ''
})

const createFormRef = ref()

// 表单验证规则
const rules = {
  name: [
    { required: true, message: '请输入知识库名称', trigger: 'blur' },
    { min: 2, max: 50, message: '长度在 2 到 50 个字符', trigger: 'blur' }
  ]
}

// 方法
const formatDate = (date: Date | string) => {
  const d = new Date(date)
  return d.toLocaleDateString('zh-CN')
}

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const getDocumentTypeTag = (type: string) => {
  const typeMap: Record<string, string> = {
    'txt': '',
    'pdf': 'success',
    'doc': 'primary',
    'docx': 'primary',
    'md': 'info'
  }
  return typeMap[type] || ''
}

const loadKnowledgeBases = async () => {
  try {
    console.log('开始加载知识库...');
    const response = await api.get('/knowledge-bases/')
    knowledgeBases.value = response
    console.log('知识库加载成功:', response.data)
    
    // 如果之前有选中的知识库，尝试重新选择它
    if (selectedKb.value) {
      const updatedKb = knowledgeBases.value.find(kb => kb.id === selectedKb.value.id)
      if (updatedKb) {
        selectedKb.value = updatedKb
      } else {
        // 如果找不到原来的知识库，则清除选择
        selectedKb.value = null
        documents.value = []
      }
    }
  } catch (error: any) {
    console.error('加载知识库失败:', error)
    ElMessage.error('加载知识库失败: ' + (error.response?.data?.detail || error.message))
    knowledgeBases.value = []
  }
}

const selectKnowledgeBase = (kb: any) => {
  selectedKb.value = kb
  loadDocuments(kb.id)
}

const loadDocuments = async (kbId: string) => {
  try {
    console.log('开始加载文档，知识库ID:', kbId)
    const response = await api.get(`/knowledge-bases/${kbId}/documents`)
    console.log('文档加载响应:', response)
    // axios 拦截器已经处理了响应，直接返回 data
    documents.value = response
    console.log('文档列表:', documents.value)
  } catch (error: any) {
    console.error('加载文档失败:', error)
    if (error.response) {
      console.error('错误响应:', error.response.status, error.response.data)
    }
    documents.value = []
  }
}

const handleKbAction = (command: string, kb: any) => {
  if (command === 'delete') {
    ElMessageBox.confirm(
      `确定要删除知识库 "${kb.name}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    ).then(async () => {
      try {
        await api.delete(`/knowledge-bases/${kb.id}`)
        ElMessage.success('删除成功')
        loadKnowledgeBases()
        if (selectedKb.value?.id === kb.id) {
          selectedKb.value = null
          documents.value = []
        }
      } catch (error) {
        ElMessage.error('删除失败')
      }
    })
  }
}

const handleFileChange = (file: any) => {
  uploadForm.value.files = file.raw ? [file.raw] : []
}

const uploadDocument = async () => {
  if (!uploadForm.value.knowledge_base_id) {
    ElMessage.warning('请选择知识库')
    return
  }

  if (!uploadForm.value.files.length) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  const formData = new FormData()
  // 后端不需要 knowledge_base_id 参数，因为已经在 URL 中指定
  uploadForm.value.files.forEach(file => {
    formData.append('files', file)
  })

  try {
    await api.post(`/knowledge-bases/${uploadForm.value.knowledge_base_id}/documents`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    ElMessage.success('文档上传成功')
    showUploadDialog.value = false

    // 刷新列表
    if (selectedKb.value?.id === uploadForm.value.knowledge_base_id) {
      loadDocuments(selectedKb.value.id)
    }

    // 重置表单
    uploadForm.value = {
      knowledge_base_id: '',
      files: []
    }
  } catch (error: any) {
    ElMessage.error('上传失败：' + (error.response?.data?.message || error.response?.data?.detail || error.message))
  }
}

const createKnowledgeBase = async () => {
  if (!createFormRef.value) return

  try {
    await createFormRef.value.validate()

    await api.post('/knowledge-bases/', {
      name: createForm.value.name,
      description: createForm.value.description
    }, {
      headers: {
        'Content-Type': 'application/json'
      }
    })

    ElMessage.success('知识库创建成功')
    showCreateDialog.value = false
    createForm.value = { name: '', description: '' }
    loadKnowledgeBases()
  } catch (error: any) {
    console.error('创建知识库失败:', error)
    if (error.response?.data?.detail) {
      ElMessage.error(error.response.data.detail)
    } else if (error.response?.data) {
      // 处理 Pydantic 验证错误
      const errorMsg = Array.isArray(error.response.data)
        ? error.response.data.map((e: any) => e.msg).join(', ')
        : error.response.data
      ElMessage.error('创建失败: ' + errorMsg)
    } else {
      ElMessage.error('创建失败: ' + (error.message || '未知错误'))
    }
  }
}

const viewDocument = (document: any) => {
  // 跳转到文档详情页
  router.push(`/document/${document.id}`)
}

const deleteDocument = async (document: any) => {
  ElMessageBox.confirm(
    `确定要删除文档 "${document.filename}" 吗？`,
    '确认删除',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await api.delete(`/knowledge-bases/documents/${document.id}`)
      ElMessage.success('删除成功')
      loadDocuments(selectedKb.value!.id)
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

onMounted(async () => {
  await loadKnowledgeBases()
})

onActivated(async () => {
  // 组件被激活时（从缓存中恢复）重新加载数据
  await loadKnowledgeBases()
})
</script>

<style scoped>
.knowledge-base-container {
  min-height: calc(100vh - 64px);
  position: relative;
  background: var(--bg-primary);
}

/* 背景装饰 */
.bg-decoration {
  position: fixed;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  z-index: -1;
  overflow: hidden;
}

.bg-decoration::before {
  content: '';
  position: absolute;
  width: 200%;
  height: 200%;
  top: -50%;
  left: -50%;
  background: radial-gradient(circle at 20% 50%, rgba(59, 130, 246, 0.1) 0%, transparent 50%),
              radial-gradient(circle at 80% 80%, rgba(139, 92, 246, 0.1) 0%, transparent 50%),
              radial-gradient(circle at 40% 20%, rgba(16, 185, 129, 0.05) 0%, transparent 50%);
  animation: bgFloat 20s ease-in-out infinite;
}

@keyframes bgFloat {
  0%, 100% {
    transform: rotate(0deg) translate(0, 0);
  }
  33% {
    transform: rotate(120deg) translate(20px, -20px);
  }
  66% {
    transform: rotate(240deg) translate(-20px, 20px);
  }
}

/* 内容包装器 */
.content-wrapper {
  max-width: 1400px;
  margin: 0 auto;
  padding: 24px;
}

/* 页面头部 */
.page-header {
  margin-bottom: 32px;
  text-align: center;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  margin: 0 0 12px 0;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.page-description {
  color: var(--text-secondary);
  font-size: 1.1rem;
  margin: 0;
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
  animation: slideInLeft 0.5s ease-out;
}

@keyframes slideInLeft {
  from {
    opacity: 0;
    transform: translateX(-20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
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

.header-actions {
  display: flex;
  gap: 8px;
}

.action-btn {

  border: none;
  border-radius: var(--radius-md);
  padding: 6px 12px;
  font-size: 0.875rem;
  font-weight: 500;
  transition: all var(--transition-fast);
}

.action-btn:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

/* 知识库列表 */
.knowledge-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.knowledge-item {
  margin-bottom: 12px;
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  cursor: pointer;
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;
}

.knowledge-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 3px;
  background: var(--primary-gradient);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform var(--transition-normal);
}

.knowledge-item:hover {
  transform: translateX(4px);
  border-color: var(--primary-color);
  box-shadow: var(--shadow-md);
}

.knowledge-item.active {
  background: rgba(59, 130, 246, 0.1);
  border-color: var(--primary-color);
}

.knowledge-item.active::before {
  transform: scaleX(1);
}

.kb-header {
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.kb-icon-wrapper {
  width: 40px;
  height: 40px;
  background: var(--primary-gradient);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.kb-icon {
  font-size: 20px;
  color: white;
}

.kb-info {
  flex: 1;
  min-width: 0;
}

.kb-title {
  font-weight: 500;
  margin-bottom: 4px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kb-meta {
  font-size: 0.875rem;
  color: var(--text-muted);
}

.more-icon {
  color: var(--text-tertiary);
  cursor: pointer;
  transition: color var(--transition-fast);
}

.more-icon:hover {
  color: var(--primary-color);
}

.kb-footer {
  padding: 0 16px 16px;
}

.kb-stats {
  display: flex;
  gap: 16px;
  font-size: 0.875rem;
  color: var(--text-tertiary);
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 主内容区域 */
.main-content {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
  box-shadow: var(--shadow-md);
  overflow: hidden;
  animation: slideInRight 0.5s ease-out;
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.detail-header {
  padding: 24px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.detail-title {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
  color: var(--text-primary);
}

.detail-description {
  margin: 8px 0 0;
  color: var(--text-secondary);
  font-size: 0.95rem;
}

.upload-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--primary-gradient);
  border: none;
  color: white;
  padding: 8px 16px;
  border-radius: var(--radius-md);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.upload-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.detail-content {
  padding: 24px;
}

/* 现代化标签页 */
.modern-tabs :deep(.el-tabs__header) {
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 24px;
}

.modern-tabs :deep(.el-tabs__nav-wrap::after) {
  background: var(--border-color);
}

.modern-tabs :deep(.el-tabs__item) {
  font-weight: 500;
  color: var(--text-secondary);
  transition: all var(--transition-fast);
}

.modern-tabs :deep(.el-tabs__item:hover) {
  color: var(--primary-color);
}

.modern-tabs :deep(.el-tabs__item.is-active) {
  color: var(--primary-color);
}

.modern-tabs :deep(.el-tabs__active-bar) {
  background: var(--primary-gradient);
  height: 3px;
}

/* 现代化表格 */
.modern-table {
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.modern-table :deep(.el-table__header) {
  background: var(--bg-tertiary);
}

.modern-table :deep(.el-table__header th) {
  background: transparent;
  color: var(--text-secondary);
  font-weight: 500;
}

.modern-table :deep(.el-table__row) {
  transition: background var(--transition-fast);
}

.modern-table :deep(.el-table__row:hover) {
  background: var(--bg-hover);
}

.document-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.document-name .el-icon {
  color: var(--primary-color);
}

/* 文档列表 */
.document-list {
  margin-top: 16px;
}

/* 统计卡片 */
.stats-container {
  padding: 8px;
}

.stat-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all var(--transition-normal);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
  border-color: var(--primary-color);
}

.stat-icon {
  width: 60px;
  height: 60px;
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  line-height: 1;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 1rem;
  color: var(--text-secondary);
}

.chart-container {
  margin-top: 24px;
}

.chart-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--text-muted);
}

.chart-placeholder p {
  margin: 0;
}

/* 空状态 */
.empty-state {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  border: 1px solid var(--border-color);
}

/* 现代化对话框 */
:deep(.modern-dialog) {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
}

:deep(.modern-dialog .el-dialog__header) {
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  border-radius: var(--radius-xl) var(--radius-xl) 0 0;
  padding: 20px 24px;
}

:deep(.modern-dialog .el-dialog__title) {
  color: var(--text-primary);
  font-weight: 600;
}

:deep(.modern-dialog .el-dialog__body) {
  padding: 24px;
}

:deep(.modern-dialog .el-dialog__footer) {
  border-top: 1px solid var(--border-color);
  padding: 16px 24px;
}

/* 现代化选择器 */
.modern-select {
  width: 100%;
}

:deep(.modern-select .el-input__wrapper) {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

:deep(.modern-select .el-input__wrapper:hover),
:deep(.modern-select .el-input__wrapper.is-focus) {
  border-color: var(--primary-color);
}

/* 现代化输入框 */
.modern-input {
  width: 100%;
}

:deep(.modern-input .el-input__wrapper) {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  transition: all var(--transition-fast);
}

:deep(.modern-input .el-input__wrapper:hover),
:deep(.modern-input .el-input__wrapper.is-focus) {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

/* 上传区域 */
.upload-area {
  border: 2px dashed var(--border-color);
  border-radius: var(--radius-lg);
  background: var(--bg-secondary);
  transition: all var(--transition-normal);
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
}

.upload-hint {
  font-size: 0.875rem;
  color: var(--text-muted);
  margin-top: 8px;
}

/* 动作按钮 */
.action-btn {
  padding: 4px 12px;
  border-radius: var(--radius-sm);
  font-size: 0.875rem;
  transition: all var(--transition-fast);
}

.action-btn:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

.action-btn.danger {
  background: transparent;
  color: var(--danger-color);
  border: 1px solid var(--danger-color);
}

.action-btn.danger:hover {
  background: var(--danger-color);
  color: white;
}

/* 滚动条美化 */
.knowledge-list::-webkit-scrollbar {
  width: 6px;
}

.knowledge-list::-webkit-scrollbar-track {
  background: var(--bg-secondary);
  border-radius: 3px;
}

.knowledge-list::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary);
  border-radius: 3px;
}

.knowledge-list::-webkit-scrollbar-thumb:hover {
  background: var(--border-hover);
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .content-wrapper {
    padding: 16px;
  }

  .page-title {
    font-size: 2rem;
  }
}

@media (max-width: 768px) {
  .content-wrapper {
    padding: 12px;
  }

  .page-title {
    font-size: 1.75rem;
  }

  .sidebar {
    margin-bottom: 16px;
  }

  .detail-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }

  .stat-card {
    flex-direction: column;
    text-align: center;
    gap: 12px;
  }

  .stat-content {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .page-title {
    font-size: 1.5rem;
  }

  .sidebar-header {
    padding: 16px;
  }

  .kb-header {
    padding: 12px;
    gap: 8px;
  }

  .kb-icon-wrapper {
    width: 32px;
    height: 32px;
  }

  .detail-header {
    padding: 16px;
  }

  .detail-content {
    padding: 16px;
  }

  .upload-area {
    padding: 32px 16px;
  }
}
</style>