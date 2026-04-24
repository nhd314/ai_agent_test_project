<template>
  <AuthGuard>
    <div class="document-detail-container page-container">
      <!-- 背景装饰 -->
      <div class="bg-decoration"></div>

      <div class="content-wrapper">
        <!-- 页面头部 -->
        <div class="page-header">
          <div class="header-content">
            <el-button
              @click="$router.go(-1)"
              class="back-btn"
              type="text"
            >
              <el-icon><ArrowLeft /></el-icon>
              返回
            </el-button>
            <h1 class="page-title">文档详情</h1>
          </div>
        </div>

        <!-- 文档基本信息 -->
        <el-card class="document-info-card" shadow="never">
          <template #header>
            <div class="card-header">
              <h2 class="document-title">{{ document?.filename || '文档信息' }}</h2>
              <div class="document-actions">
                <el-button
                  type="primary"
                  @click="exportDocument"
                  :icon="Download"
                  size="small"
                >
                  导出文档
                </el-button>
              </div>
            </div>
          </template>

          <el-descriptions :column="3" border>
            <el-descriptions-item label="文档ID">
              {{ document?.id }}
            </el-descriptions-item>
            <el-descriptions-item label="文档类型">
              <el-tag :type="getDocumentTypeTag(document?.file_type)" size="small">
                {{ document?.file_type }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="文件大小">
              {{ formatFileSize(document?.file_size) }}
            </el-descriptions-item>
            <el-descriptions-item label="分段数量">
              {{ document?.chunk_count || 0 }}
            </el-descriptions-item>
            <el-descriptions-item label="上传时间">
              {{ formatDate(document?.created_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="所属知识库">
              {{ document?.knowledge_base_name }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 文档内容标签页 -->
        <el-card class="content-card" shadow="never" style="margin-top: 24px;">
          <template #header>
            <div class="card-header">
              <h3>文档内容</h3>
            </div>
          </template>

          <el-tabs v-model="activeTab" class="modern-tabs">
            <!-- 文档分段标签页 -->
            <el-tab-pane label="文档分段" name="chunks">
              <div class="chunks-container">
                <div v-if="!document?.chunks?.length" class="empty-state">
                  <el-empty description="暂无文档分段" />
                </div>
                <div v-else>
                  <el-collapse v-model="activeChunk" accordion>
                    <el-collapse-item
                      v-for="(chunk, index) in document.chunks"
                      :key="index"
                      :name="index"
                    >
                      <template #title>
                        <div class="chunk-title">
                          <span class="chunk-index">分段 {{ index + 1 }}</span>
                          <span class="chunk-length">({{ chunk.length }} 字符)</span>
                        </div>
                      </template>
                      <div class="chunk-content">
                        <pre>{{ chunk }}</pre>
                      </div>
                    </el-collapse-item>
                  </el-collapse>
                </div>
              </div>
            </el-tab-pane>

            <!-- 召回测试标签页 -->
            <el-tab-pane label="召回测试" name="recall">
              <div class="recall-container">
                <div class="recall-form">
                  <el-form :model="recallForm" :rules="recallRules" ref="recallFormRef" label-width="100px">
                    <el-form-item label="查询内容" prop="query">
                      <el-input
                        v-model="recallForm.query"
                        type="textarea"
                        :rows="3"
                        placeholder="请输入查询内容，系统将在此文档中查找相关信息"
                        class="modern-input"
                      />
                    </el-form-item>
                    <el-form-item label="返回数量" prop="top_k">
                      <el-slider
                        v-model="recallForm.top_k"
                        :min="1"
                        :max="20"
                        :step="1"
                        show-stops
                      />
                      <div class="slider-value">{{ recallForm.top_k }} 条结果</div>
                    </el-form-item>
                    <el-form-item>
                      <el-button
                        type="primary"
                        @click="performRecallTest"
                        :loading="recallLoading"
                        class="recall-btn"
                      >
                        <el-icon><Search /></el-icon>
                        开始测试
                      </el-button>
                    </el-form-item>
                  </el-form>
                </div>

                <!-- 测试结果 -->
                <div v-if="recallResults.length > 0" class="recall-results">
                  <h4 class="results-title">召回结果</h4>
                  <div class="results-list">
                    <div
                      v-for="(result, index) in recallResults"
                      :key="index"
                      class="result-item"
                    >
                      <div class="result-header">
                        <span class="result-rank">#{{ index + 1 }}</span>
                        <div class="result-score">
                          <el-progress
                            :percentage="result.score * 100"
                            :format="(val) => (val).toFixed(1) + '%'"
                            :stroke-width="6"
                            :show-text="false"
                            :color="getScoreColor(result.score)"
                          />
                          <span class="score-text">{{ (result.score * 100).toFixed(1) }}%</span>
                        </div>
                      </div>
                      <div class="result-content">
                        <pre>{{ result.content }}</pre>
                      </div>
                      <div class="result-meta" v-if="result.chunk_index !== undefined">
                        <span class="chunk-ref">来源：分段 {{ result.chunk_index + 1 }}</span>
                        <span class="distance" v-if="result.distance !== undefined">
                          距离：{{ result.distance.toFixed(4) }}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </div>
    </div>
  </AuthGuard>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  ArrowLeft,
  Download,
  Search
} from '@element-plus/icons-vue'
import api from '@/utils/axios'
import AuthGuard from '@/components/AuthGuard.vue'

const route = useRoute()
const router = useRouter()

// 响应式数据
const document = ref<any>(null)
const activeTab = ref('chunks')
const activeChunk = ref([0])
const recallForm = ref({
  query: '',
  top_k: 5
})
const recallResults = ref<any[]>([])
const recallLoading = ref(false)
const recallFormRef = ref()

// 表单验证规则
const recallRules = {
  query: [
    { required: true, message: '请输入查询内容', trigger: 'blur' },
    { min: 1, max: 500, message: '长度在 1 到 500 个字符', trigger: 'blur' }
  ]
}

// 方法
const formatDate = (date: Date | string) => {
  if (!date) return '-'
  const d = new Date(date)
  return d.toLocaleString('zh-CN')
}

const formatFileSize = (bytes: number) => {
  if (!bytes) return '-'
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

const getScoreColor = (score: number) => {
  if (score >= 0.8) return '#67c23a'
  if (score >= 0.6) return '#e6a23c'
  return '#f56c6c'
}

// 确保document.chunks存在
const getDocumentChunks = () => {
  if (!document.value) return []
  return document.value.chunks || []
}

const loadDocument = async () => {
  const docId = route.params.id as string
  if (!docId) {
    ElMessage.error('文档ID不能为空')
    router.go(-1)
    return
  }

  try {
    // 使用新的API端点
    const response = await api.get(`/documents/${docId}/detail`)
    document.value = response

    // 设置知识库名称（如果有）
    if (document.value.knowledge_base_id) {
      // 这里可以添加获取知识库详情的逻辑
      // document.value.knowledge_base_name = await getKnowledgeBaseName(document.value.knowledge_base_id)
    }
  } catch (error: any) {
    console.error('加载文档失败:', error)
    ElMessage.error('加载文档失败: ' + (error.response?.data?.detail || error.message))
    router.go(-1)
  }
}

const exportDocument = async () => {
  if (!document.value) return

  try {
    // 获取文件路径并下载
    const filePath = document.value.metadata?.file_path
    if (filePath) {
      // 由于是本地文件，直接通过相对路径访问
      const link = document.createElement('a')
      // 根据后端路径调整
      link.href = `/api/documents/${document.value.id}/download`
      link.download = document.value.filename
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      ElMessage.success('文件下载开始')
    }
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

const performRecallTest = async () => {
  if (!recallFormRef.value) return

  try {
    await recallFormRef.value.validate()
    recallLoading.value = true

    const docId = route.params.id as string
    const response = await api.post(`/documents/${docId}/test-recall`, {
      query: recallForm.value.query,
      top_k: recallForm.value.top_k
    })

    recallResults.value = response.results || []
  } catch (error: any) {
    console.error('召回测试失败:', error)
    ElMessage.error('召回测试失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    recallLoading.value = false
  }
}

onMounted(async () => {
  await loadDocument()
})
</script>

<style scoped>
.document-detail-container {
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
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

/* 页面头部 */
.page-header {
  margin-bottom: 32px;
}

.header-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.back-btn {
  color: var(--text-secondary);
  transition: color var(--transition-fast);
}

.back-btn:hover {
  color: var(--primary-color);
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

/* 卡片样式 */
.document-info-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.content-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.document-title {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--text-primary);
}

.document-actions {
  display: flex;
  gap: 8px;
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

/* 文档分段 */
.chunks-container {
  margin-top: 16px;
}

.chunk-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 500;
  color: var(--text-primary);
}

.chunk-index {
  color: var(--primary-color);
}

.chunk-length {
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.chunk-content {
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  margin-top: 8px;
}

.chunk-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--text-primary);
  font-family: inherit;
}

/* 召回测试 */
.recall-container {
  margin-top: 16px;
}

.recall-form {
  background: var(--bg-secondary);
  padding: 24px;
  border-radius: var(--radius-md);
  margin-bottom: 24px;
}

.slider-value {
  text-align: center;
  margin-top: 8px;
  color: var(--text-secondary);
  font-size: 0.875rem;
}

.recall-btn {
  background: var(--primary-gradient);
  border: none;
  color: white;
  padding: 10px 24px;
  border-radius: var(--radius-md);
  font-weight: 500;
  transition: all var(--transition-fast);
}

.recall-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
}

.recall-results {
  margin-top: 24px;
}

.results-title {
  margin: 0 0 16px;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-primary);
}

.results-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-item {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  overflow: hidden;
  transition: all var(--transition-fast);
}

.result-item:hover {
  border-color: var(--primary-color);
  box-shadow: var(--shadow-md);
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
}

.result-rank {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--primary-color);
}

.result-score {
  display: flex;
  align-items: center;
  gap: 12px;
}

.score-text {
  font-weight: 600;
  color: var(--text-primary);
}

.result-content {
  padding: 16px;
}

.result-content pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-all;
  color: var(--text-primary);
  font-family: inherit;
  background: var(--bg-primary);
  padding: 12px;
  border-radius: var(--radius-sm);
}

.result-meta {
  display: flex;
  gap: 16px;
  padding: 12px 16px;
  background: var(--bg-tertiary);
  border-top: 1px solid var(--border-color);
  font-size: 0.875rem;
  color: var(--text-secondary);
}

.chunk-ref,
.distance {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 空状态 */
.empty-state {
  padding: 40px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .content-wrapper {
    padding: 16px;
  }

  .page-title {
    font-size: 1.5rem;
  }

  .header-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .recall-form {
    padding: 16px;
  }

  .result-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .result-score {
    width: 100%;
  }

  .result-meta {
    flex-direction: column;
    gap: 8px;
  }
}

@media (max-width: 480px) {
  .page-title {
    font-size: 1.25rem;
  }

  .descriptions {
    :deep(.el-descriptions) {
      font-size: 0.875rem;
    }
  }

  .document-actions {
    flex-direction: column;
  }

  .recall-btn {
    width: 100%;
  }
}
</style>