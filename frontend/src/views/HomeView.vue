<template>
  <div class="home page-container">
    <!-- 登录状态检查 -->
    <div v-if="!isLoggedIn" class="auth-warning">
      <el-alert
        title="请先登录"
        type="warning"
        :closable="false"
        show-icon
      >
        <p>您需要先登录才能使用平台功能</p>
        <el-button type="primary" @click="$router.push('/login')">立即登录</el-button>
      </el-alert>
    </div>

    <el-row :gutter="20" class="hero-section" v-else>
      <el-col :span="24" class="text-center">
        <h1 class="title">智能体平台</h1>
        <p class="subtitle">基于AI的智能对话系统</p>
        <el-button type="primary" size="large" @click="$router.push('/chat')">
          开始对话
        </el-button>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="features-section" v-if="isLoggedIn">
      <el-col :span="8">
        <el-card class="feature-card">
          <template #header>
            <div class="card-header">
              <el-icon><ChatRound /></el-icon>
              <span>多智能体支持</span>
            </div>
          </template>
          <p>支持多种类型的AI智能体，包括助手、专家、工具等</p>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="feature-card">
          <template #header>
            <div class="card-header">
              <el-icon><Setting /></el-icon>
              <span>灵活配置</span>
            </div>
          </template>
          <p>可根据需求自定义智能体行为和响应风格</p>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="feature-card">
          <template #header>
            <div class="card-header">
              <el-icon><DataLine /></el-icon>
              <span>实时交互</span>
            </div>
          </template>
          <p>流畅的实时对话体验，支持多轮对话</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ChatRound, Setting, DataLine } from '@element-plus/icons-vue'
import { ref, onMounted } from 'vue'

const isLoggedIn = ref(false)

onMounted(() => {
  const token = localStorage.getItem('token')
  isLoggedIn.value = !!token
})
</script>

<style scoped>
.home {
  padding: 40px 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.auth-warning {
  margin-bottom: 40px;
}

.hero-section {
  margin-bottom: 60px;
}

.title {
  font-size: 48px;
  font-weight: bold;
  margin-bottom: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.subtitle {
  font-size: 20px;
  color: #666;
  margin-bottom: 40px;
}

.features-section {
  margin-top: 40px;
}

.feature-card {
  height: 100%;
  transition: transform 0.3s ease;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
}
</style>