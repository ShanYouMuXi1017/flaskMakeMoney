<template>
  <div class="layout">
    <AppHeader />
    <div class="main-content">
      <h1>欢迎使用 Flask Vue Demo</h1>
      <div class="content-grid">
        <el-card class="feature-card">
          <template #header>
            <h3>🚀 技术栈</h3>
          </template>
          <ul>
            <li>后端：Flask + SQLAlchemy + JWT</li>
            <li>前端：Vue3 + Element Plus + Pinia</li>
            <li>数据库：MySQL</li>
            <li>构建工具：Vite</li>
          </ul>
        </el-card>
        
        <el-card class="feature-card">
          <template #header>
            <h3>✨ 主要功能</h3>
          </template>
          <ul>
            <li>用户注册与登录</li>
            <li>JWT令牌认证</li>
            <li>响应式界面设计</li>
            <li>RESTful API</li>
          </ul>
        </el-card>
        
        <el-card class="feature-card">
          <template #header>
            <h3>🔧 快速开始</h3>
          </template>
          <div class="actions">
            <el-button v-if="!authStore.isAuthenticated" type="primary" @click="$router.push('/login')">
              立即登录
            </el-button>
            <el-button v-else type="success" @click="$router.push('/dashboard')">
              进入控制台
            </el-button>
          </div>
        </el-card>
      </div>
      
      <div class="stats-section">
        <el-card>
          <template #header>
            <h3>📊 系统状态</h3>
          </template>
          <div class="stats-grid">
            <div class="stat-item">
              <div class="stat-value">{{ stats.users }}</div>
              <div class="stat-label">注册用户</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.status }}</div>
              <div class="stat-label">系统状态</div>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { systemAPI } from '@/api'
import AppHeader from '@/components/AppHeader.vue'

const authStore = useAuthStore()

const stats = ref({
  users: 0,
  status: '检查中...'
})

const checkSystemHealth = async () => {
  try {
    await systemAPI.healthCheck()
    stats.value.status = '正常'
    // 这里可以添加更多统计数据的API调用
    stats.value.users = 1
  } catch (error) {
    stats.value.status = '异常'
  }
}

onMounted(() => {
  checkSystemHealth()
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f5f5;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

h1 {
  text-align: center;
  color: #333;
  margin-bottom: 40px;
  font-size: 2.5em;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.feature-card {
  text-align: center;
}

.feature-card ul {
  list-style: none;
  padding: 0;
}

.feature-card li {
  padding: 8px 0;
  color: #666;
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stats-section {
  margin-top: 40px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  text-align: center;
}

.stat-item {
  padding: 20px;
}

.stat-value {
  font-size: 2em;
  font-weight: bold;
  color: #409eff;
  margin-bottom: 5px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}
</style>
