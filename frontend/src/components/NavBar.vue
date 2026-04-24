<template>
  <nav class="modern-nav" :class="{ scrolled: isScrolled }">
    <div class="nav-container">
      <div class="nav-left">
        <router-link to="/" class="nav-logo">
          <div class="logo-icon">
            <el-icon size="24"><Cpu /></el-icon>
          </div>
          <span class="logo-text">AI Agent</span>
        </router-link>

        <div class="nav-menu">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            class="nav-item"
            :class="{ active: activeIndex === item.path }"
          >
            <el-icon><component :is="item.icon" /></el-icon>
            <span>{{ item.name }}</span>
          </router-link>
        </div>
      </div>

      <div class="nav-right">
        <button class="theme-toggle" @click="toggleTheme" title="切换主题">
          <el-icon  v-if="isLight" ><Moon/></el-icon>
          <el-icon v-else><Sunny /></el-icon>
        </button>

        <router-link
            to="/login"
            class="auth-btn"
            v-if="!isLoggedIn"
          >
            <el-icon><User /></el-icon>
            <span>登录</span>
          </router-link>

        <el-dropdown v-else trigger="click" @command="handleUserAction" class="user-dropdown">
          <div class="user-avatar">
            <el-icon><User /></el-icon>
            <span class="username">{{ user?.username || '用户' }}</span>
            <el-icon class="dropdown-arrow"><ArrowDown /></el-icon>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><UserFilled /></el-icon>
                个人资料
              </el-dropdown-item>
              <el-dropdown-item command="settings">
                <el-icon><Setting /></el-icon>
                设置
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">
                <el-icon><SwitchButton /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </div>
  </nav>
</template>

<script setup lang="ts">
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import {
  Cpu,
  Document,
  ChatDotRound,
  Setting,
  User,
  SwitchButton,
  ArrowDown,
  Moon,
  Sunny,
  UserFilled
} from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useThemeStore } from '@/stores/theme'

const router = useRouter()
const route = useRoute()
const themeStore = useThemeStore()
const isLight = computed(() => themeStore.isLight)
const isScrolled = ref(false)

// 滚动监听
const handleScroll = () => {
  isScrolled.value = window.scrollY > 10
}

onMounted(() => {
  window.addEventListener('scroll', handleScroll)
  themeStore.initTheme()
})

onUnmounted(() => {
  window.removeEventListener('scroll', handleScroll)
})

const activeIndex = computed(() => route.path)

const isLoggedIn = computed(() => !!localStorage.getItem('token'))

const user = computed(() => {
  const userData = localStorage.getItem('user')
  return userData ? JSON.parse(userData) : null
})

const navItems = [
  {
    path: '/agents',
    name: '智能体',
    icon: 'Cpu'
  },
  {
    path: '/knowledge-base',
    name: '知识库',
    icon: 'Document'
  },
  {
    path: '/chat',
    name: '聊天',
    icon: 'ChatDotRound'
  },
  {
    path: '/settings',
    name: '设置',
    icon: 'Setting'
  }
]

const toggleTheme = () => {
  themeStore.toggleTheme()
  ElMessage.success(`已切换到${themeStore.isLight ? '浅色' : '深色'}主题`)
}

const handleUserAction = async (command: string) => {
  switch (command) {
    case 'profile':
      router.push('/settings')
      break
    case 'settings':
      router.push('/settings')
      break
    case 'logout':
      try {
        await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        // 清除本地存储
        localStorage.removeItem('token')
        localStorage.removeItem('user')

        // 跳转到登录页
        router.push('/login')
      } catch {
        // 用户取消
      }
      break
  }
}

onMounted(() => {
  themeStore.initTheme()
})
</script>

<style scoped>
.modern-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: var(--z-fixed);
  background: var(--bg-glass);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow-md);
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;
}

/* 深色主题导航栏背景 */
.modern-nav::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 50%, rgba(79, 172, 254, 0.05) 100%);
  z-index: -2;
}

/* 浅色主题导航栏背景 */
.light-theme .modern-nav::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(250, 112, 154, 0.03) 50%, rgba(79, 172, 254, 0.05) 100%);
  z-index: -2;
}

/* 导航栏彩色条纹 */
.modern-nav::after {
  content: '';
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--rainbow-gradient);
  opacity: 0.8;
  z-index: -1;
}

.modern-nav.scrolled {
  background: var(--bg-card);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

.light-theme .modern-nav.scrolled::before {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(250, 112, 154, 0.05) 50%, rgba(79, 172, 254, 0.08) 100%);
}

.nav-container {
  max-width: 1400px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 2rem;
  height: 64px;
  position: relative;
  z-index: 1;
}

.nav-left {
  display: flex;
  align-items: center;
  gap: 2rem;
}

.nav-logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  color: var(--text-primary);
  transition: all var(--transition-fast);
}

.nav-logo:hover {
  transform: scale(1.05);
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-md);
  position: relative;
  overflow: hidden;
}

.logo-icon::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.6s;
}

.logo-icon:hover::before {
  left: 100%;
}

.logo-text {
  font-size: 1.25rem;
  font-weight: 700;
  background: var(--primary-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  position: relative;
  display: inline-block;
}

/* 浅色主题下 Logo 渐变调整 */
.light-theme .logo-icon {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
}

.light-theme .logo-text {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
}

.nav-menu {
  display: flex;
  gap: 0.5rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: var(--radius-md);
  text-decoration: none;
  color: var(--text-secondary);
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;
  background: transparent;
}

.nav-item::before {
  content: '';
  position: absolute;
  bottom: 0;
  left: 50%;
  width: 0;
  height: 2px;
  background: var(--primary-gradient);
  transform: translateX(-50%);
  transition: width var(--transition-normal);
}

.nav-item::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%);
  opacity: 0;
  transition: opacity var(--transition-normal);
  border-radius: var(--radius-md);
}

.nav-item:hover {
  color: var(--text-primary);
  transform: translateY(-2px);
}

.nav-item:hover::after {
  opacity: 1;
}

.nav-item.active {
  color: var(--text-primary);
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.05) 100%);
}

.nav-item.active::before {
  width: 100%;
}

/* 浅色主题导航项 */
.light-theme .nav-item:hover {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(250, 112, 154, 0.05) 100%);
}

.light-theme .nav-item.active {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(250, 112, 154, 0.05) 100%);
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.theme-toggle {
  width: 40px;
  height: 40px;
  border: none;
  border-radius: var(--radius-md);
  background: var(--bg-secondary);
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-normal);
  position: relative;
  overflow: hidden;
}

.theme-toggle::before {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  width: 0;
  height: 0;
  border-radius: 50%;
  background: var(--primary-color);
  transform: translate(-50%, -50%);
  transition: width 0.6s, height 0.6s;
}

.theme-toggle:hover::before {
  width: 100%;
  height: 100%;
}

.theme-toggle:hover {
  background: var(--primary-color);
  color: white;
  transform: rotate(180deg) scale(1.1);
}

.theme-toggle:active {
  transform: rotate(180deg) scale(0.95);
}

.auth-btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1.25rem;
  border-radius: var(--radius-md);
  background: var(--primary-gradient);
  color: white;
  text-decoration: none;
  transition: all var(--transition-normal);
  font-weight: 600;
  letter-spacing: 0.025em;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.auth-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
  transition: left 0.6s;
}

.auth-btn:hover::before {
  left: 100%;
}

.auth-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.5);
}

/* 浅色主题按钮 */
.light-theme .auth-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.2);
}

/* 复制el-menu-item样式以确保一致性 */
:deep(.auth-btn) {
  position: relative;
  line-height: 1.5;
  white-space: nowrap;
}

:deep(.auth-btn .el-icon) {
  margin-right: 0.5rem;
}

.user-dropdown {
  position: relative;
}

.user-avatar {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 1rem;
  border-radius: var(--radius-md);
  background: var(--bg-secondary);
  color: var(--text-primary);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.user-avatar:hover {
  background: var(--bg-hover);
}

.username {
  font-weight: 500;
}

.dropdown-arrow {
  font-size: 12px;
  transition: transform var(--transition-fast);
}

.user-dropdown:hover .dropdown-arrow {
  transform: rotate(180deg);
}

/* 浅色主题样式 */
.light-theme .modern-nav {
  background: rgba(255, 255, 255, 0.95);
  border-bottom-color: #e5e7eb;
}

.light-theme .logo-text {
  background: linear-gradient(135deg, #1f2937 0%, #374151 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.light-theme .nav-item {
  color: #4b5563;
}

.light-theme .nav-item:hover {
  color: #1f2937;
  background: rgba(31, 41, 55, 0.1);
}

.light-theme .nav-item.active {
  color: #1f2937;
  background: rgba(31, 41, 55, 0.2);
}

.light-theme .theme-toggle {
  background: #f3f4f6;
  color: #4b5563;
}

.light-theme .theme-toggle:hover {
  background: #e5e7eb;
}

.light-theme .auth-btn {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.light-theme .user-avatar {
  background: #f3f4f6;
  color: #1f2937;
}

.light-theme .user-avatar:hover {
  background: #e5e7eb;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .nav-container {
    padding: 0 1rem;
  }

  .nav-menu {
    gap: 0.25rem;
  }

  .nav-item {
    padding: 0.5rem 0.75rem;
    font-size: 0.9rem;
  }

  .auth-btn {
    padding: 0.5rem 1rem;
    font-size: 0.9rem;
  }

  .user-avatar {
    padding: 0.5rem 0.75rem;
  }

  .username {
    display: none;
  }
}

@media (max-width: 640px) {
  .nav-menu {
    display: none;
  }
}
</style>