<template>
  <div class="theme-test page-container">
    <div class="page-header">
      <h1>主题测试页面</h1>
      <p>这个页面用于测试主题切换功能</p>
    </div>

    <el-row :gutter="20">
      <el-col :span="8">
        <el-card class="test-card">
          <template #header>
            <span>背景色测试</span>
          </template>
          <div class="color-box bg-primary">主背景色</div>
          <div class="color-box bg-secondary">次要背景色</div>
          <div class="color-box bg-card">卡片背景色</div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="test-card">
          <template #header>
            <span>文字色测试</span>
          </template>
          <div class="text-box text-primary">主要文字</div>
          <div class="text-box text-secondary">次要文字</div>
          <div class="text-box text-tertiary"> tertiary 文字</div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="test-card">
          <template #header>
            <span>组件测试</span>
          </template>
          <el-button type="primary">主要按钮</el-button>
          <el-button type="success">成功按钮</el-button>
          <el-input placeholder="输入框测试" />
        </el-card>
      </el-col>
    </el-row>

    <el-card class="test-card" style="margin-top: 20px;">
      <template #header>
        <span>当前主题状态</span>
      </template>
      <p>当前是 {{ themeStore.isLight ? '浅色' : '深色' }} 主题</p>
      <el-button @click="themeStore.toggleTheme">切换主题</el-button>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { useThemeStore } from '@/stores/theme'

const themeStore = useThemeStore()
</script>

<style scoped>
.theme-test {
  padding: 20px;
}

.test-card {
  height: 100%;
}

.color-box {
  height: 60px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  border-radius: 8px;
}

.bg-primary {
  background-color: var(--bg-primary);
}

.bg-secondary {
  background-color: var(--bg-secondary);
}

.bg-card {
  background-color: var(--bg-card);
}

.text-box {
  height: 40px;
  margin-bottom: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 8px;
  border: 1px solid var(--border-color);
}

.text-primary {
  background-color: var(--bg-secondary);
  color: var(--text-primary);
}

.text-secondary {
  background-color: var(--bg-tertiary);
  color: var(--text-primary);
}

.text-tertiary {
  background-color: var(--bg-card);
  color: var(--text-primary);
}
</style>