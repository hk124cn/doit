<template>
  <div id="app">
    <el-container>
      <el-aside width="200px" v-if="isAuthenticated">
        <el-menu
          default-active="/problems"
          router
          background-color="#545c64"
          text-color="#fff"
          active-text-color="#ffd04b"
        >
          <el-menu-item index="/problems">
            <el-icon><List /></el-icon>
            <span>题目列表</span>
          </el-menu-item>
          <el-menu-item index="/challenge">
            <el-icon><Trophy /></el-icon>
            <span>挑战模式</span>
          </el-menu-item>
          <el-menu-item index="/ai-config" v-if="isAuthenticated">
            <el-icon><Setting /></el-icon>
            <span>AI配置</span>
          </el-menu-item>
          <el-menu-item index="/analytics" v-if="isAuthenticated">
            <el-icon><TrendCharts /></el-icon>
            <span>学习分析</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      
      <el-container>
        <el-header v-if="isAuthenticated">
          <div class="header-content">
            <span class="title">编程练习系统</span>
            <div class="user-info">
              <el-dropdown @command="handleCommand">
                <span class="el-dropdown-link">
                  {{ currentUser?.username || '用户' }}
                  <el-icon class="el-icon--right"><arrow-down /></el-icon>
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="logout">退出登录</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </div>
        </el-header>
        
        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
    
    <!-- Login/Register Page -->
    <router-view v-if="!isAuthenticated" name="auth" />
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const isAuthenticated = computed(() => authStore.isAuthenticated)
const currentUser = computed(() => authStore.user)

onMounted(() => {
  // Check auth status on load
  const token = localStorage.getItem('token')
  if (token && !authStore.isAuthenticated) {
    authStore.setToken(token)
  }
})

const handleCommand = (command) => {
  if (command === 'logout') {
    authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  }
}
</script>

<style scoped>
#app {
  height: 100vh;
}
.el-container {
  height: 100%;
}
.el-aside {
  background-color: #545c64;
  height: 100%;
}
.el-menu {
  height: 100%;
  border-right: none;
}
.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
}
.title {
  font-size: 18px;
  font-weight: bold;
  color: #333;
}
.user-info {
  display: flex;
  align-items: center;
}
.el-dropdown-link {
  cursor: pointer;
  display: flex;
  align-items: center;
  color: #333;
}
.el-main {
  padding: 20px;
  background-color: #f5f5f5;
}
</style>
