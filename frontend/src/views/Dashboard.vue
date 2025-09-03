<template>
  <div class="layout">
    <AppHeader />
    <div class="dashboard-content">
      <div class="welcome-section">
        <el-card>
          <h2>欢迎回来，{{ authStore.user?.username }}！</h2>
          <p>这是您的个人控制台</p>
        </el-card>
      </div>
      
      <div class="dashboard-grid">
        <el-card class="dashboard-card">
          <template #header>
            <h3>👤 个人信息</h3>
          </template>
          <div class="info-item">
            <span class="label">用户名：</span>
            <span>{{ authStore.user?.username }}</span>
          </div>
          <div class="info-item">
            <span class="label">邮箱：</span>
            <span>{{ authStore.user?.email }}</span>
          </div>
          <div class="info-item">
            <span class="label">注册时间：</span>
            <span>{{ formatDate(authStore.user?.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="label">最后登录：</span>
            <span>{{ formatDate(authStore.user?.last_login) }}</span>
          </div>
          <div class="actions">
            <el-button type="primary" @click="$router.push('/profile')">
              编辑资料
            </el-button>
          </div>
        </el-card>
        
        <el-card class="dashboard-card">
          <template #header>
            <h3>📊 统计信息</h3>
          </template>
          <div class="stats">
            <div class="stat-item">
              <div class="stat-number">{{ stats.loginCount }}</div>
              <div class="stat-label">登录次数</div>
            </div>
            <div class="stat-item">
              <div class="stat-number">{{ authStore.user?.is_admin ? '管理员' : '普通用户' }}</div>
              <div class="stat-label">用户角色</div>
            </div>
          </div>
        </el-card>
        
        <el-card class="dashboard-card">
          <template #header>
            <h3>🔧 快速操作</h3>
          </template>
          <div class="quick-actions">
            <el-button v-if="authStore.isAdmin" type="warning" @click="$router.push('/users')">
              用户管理
            </el-button>
            <el-button v-if="authStore.isAdmin" type="danger" @click="$router.push('/monitor')">
              系统监控
            </el-button>
            <el-button type="info" @click="refreshUserInfo">
              刷新信息
            </el-button>
            <el-button type="danger" @click="handleLogout">
              退出登录
            </el-button>
          </div>
        </el-card>
        
        <el-card class="dashboard-card">
          <template #header>
            <h3>📝 最近活动</h3>
          </template>
          <div class="activity-list">
            <div class="activity-item">
              <div class="activity-time">{{ formatDate(authStore.user?.last_login) }}</div>
              <div class="activity-desc">最后一次登录</div>
            </div>
            <div class="activity-item">
              <div class="activity-time">{{ formatDate(authStore.user?.created_at) }}</div>
              <div class="activity-desc">账户注册</div>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import AppHeader from '@/components/AppHeader.vue'

const router = useRouter()
const authStore = useAuthStore()

const stats = ref({
  loginCount: 1
})

const formatDate = (dateString) => {
  if (!dateString) return '暂无'
  return new Date(dateString).toLocaleString('zh-CN')
}

const refreshUserInfo = async () => {
  try {
    await authStore.updateUser()
    ElMessage.success('用户信息已刷新')
  } catch (error) {
    ElMessage.error('刷新用户信息失败')
  }
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要退出登录吗？',
      '确认退出',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    authStore.logout()
    ElMessage.success('已退出登录')
    router.push('/')
  } catch (error) {
    // 用户取消操作
  }
}

onMounted(() => {
  // 页面加载时可以获取更多统计数据
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f5f5;
}

.dashboard-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.welcome-section {
  margin-bottom: 20px;
}

.welcome-section h2 {
  color: #333;
  margin-bottom: 10px;
}

.welcome-section p {
  color: #666;
}

.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 20px;
}

.dashboard-card .info-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.dashboard-card .info-item:last-child {
  border-bottom: none;
}

.label {
  font-weight: bold;
  color: #666;
}

.actions {
  margin-top: 20px;
  text-align: center;
}

.stats {
  display: flex;
  justify-content: space-around;
  text-align: center;
}

.stat-item {
  flex: 1;
}

.stat-number {
  font-size: 2em;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  color: #666;
  margin-top: 5px;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.activity-list {
  max-height: 200px;
  overflow-y: auto;
}

.activity-item {
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.activity-item:last-child {
  border-bottom: none;
}

.activity-time {
  font-size: 12px;
  color: #999;
}

.activity-desc {
  color: #666;
  margin-top: 5px;
}
</style>
