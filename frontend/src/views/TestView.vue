<template>
  <AuthGuard>
    <div class="test-container page-container">
    <h1>API 连接测试</h1>

    <el-card>
      <template #header>
        <span>后端健康检查</span>
      </template>
      <el-button type="primary" @click="checkHealth" :loading="loading">
        检查连接
      </el-button>
      <div v-if="healthResult" class="result">
        <p>状态: {{ healthResult.status }}</p>
      </div>
    </el-card>

    <el-card style="margin-top: 20px;">
      <template #header>
        <span>API 测试</span>
      </template>
      <el-button type="success" @click="testAPI" :loading="loading">
        测试 API
      </el-button>
      <div v-if="apiResult" class="result">
        <p>响应: {{ JSON.stringify(apiResult) }}</p>
      </div>
    </el-card>
  </div>
  </AuthGuard>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const loading = ref(false)
const healthResult = ref(null)
const apiResult = ref(null)

const checkHealth = async () => {
  loading.value = true
  try {
    const response = await fetch('http://localhost:8000/health')
    healthResult.value = await response.json()
  } catch (error) {
    healthResult.value = { error: error.message }
  } finally {
    loading.value = false
  }
}

const testAPI = async () => {
  loading.value = true
  try {
    const response = await fetch('/api/health')
    apiResult.value = await response.json()
  } catch (error) {
    apiResult.value = { error: error.message }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.test-container {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
}

.result {
  margin-top: 20px;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
}
</style>