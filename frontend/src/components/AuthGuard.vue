<template>
  <div v-if="loading" class="auth-guard">
    <el-loading-spinner>加载中...</el-loading-spinner>
  </div>
  <slot v-else-if="!loading && isAuthenticated" />
  <template v-else>
    <div class="auth-guard">
      <el-card>
        <h3>需要登录</h3>
        <p>请先登录后再访问此页面</p>
        <el-button type="primary" @click="router.push('/login')">去登录</el-button>
      </el-card>
    </div>
  </template>
</template>

<script setup lang="ts">
import { ref, onMounted, provide } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(true)
const isAuthenticated = ref(false)

provide('isAuthenticated', isAuthenticated)
provide('loading', loading)

const checkAuth = () => {
  const token = localStorage.getItem('token')
  isAuthenticated.value = !!token
  loading.value = false

  // 如果没有 token 且不是登录页面，重定向到登录页
  if (!token && window.location.pathname !== '/login') {
    router.push('/login')
  }
}

onMounted(() => {
  checkAuth()
})
</script>

<style scoped>
.auth-guard {
  height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>