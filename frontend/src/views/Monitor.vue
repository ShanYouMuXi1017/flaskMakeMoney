<template>
  <div class="layout">
    <AppHeader />
    <div class="monitor-content">
      <el-row :gutter="20">
        <!-- 系统概览 -->
        <el-col :span="24">
          <el-card>
            <template #header>
              <div class="card-header">
                <h2>系统监控</h2>
                <div class="header-actions">
                  <el-button @click="refreshData" :loading="loading">
                    <el-icon><Refresh /></el-icon>
                    刷新
                  </el-button>
                  <el-switch 
                    v-model="autoRefresh"
                    active-text="自动刷新"
                    @change="toggleAutoRefresh"
                  />
                </div>
              </div>
            </template>
            
            <!-- 实时指标 -->
            <el-row :gutter="20" class="metrics-row">
              <el-col :span="6">
                <div class="metric-card cpu">
                  <div class="metric-icon">
                    <el-icon><Monitor /></el-icon>
                  </div>
                  <div class="metric-info">
                    <div class="metric-label">CPU使用率</div>
                    <div class="metric-value">{{ realtimeData.cpu?.toFixed(1) || 0 }}%</div>
                    <div :class="['metric-status', getCpuStatus()]">
                      {{ getCpuStatusText() }}
                    </div>
                  </div>
                </div>
              </el-col>
              
              <el-col :span="6">
                <div class="metric-card memory">
                  <div class="metric-icon">
                    <el-icon><Monitor /></el-icon>
                  </div>
                  <div class="metric-info">
                    <div class="metric-label">内存使用率</div>
                    <div class="metric-value">{{ realtimeData.memory?.percent?.toFixed(1) || 0 }}%</div>
                    <div :class="['metric-status', getMemoryStatus()]">
                      {{ getMemoryStatusText() }}
                    </div>
                  </div>
                </div>
              </el-col>
              
              <el-col :span="6">
                <div class="metric-card disk">
                  <div class="metric-icon">
                    <el-icon><Monitor /></el-icon>
                  </div>
                  <div class="metric-info">
                    <div class="metric-label">磁盘使用率</div>
                    <div class="metric-value">{{ realtimeData.disk?.percent?.toFixed(1) || 0 }}%</div>
                    <div :class="['metric-status', getDiskStatus()]">
                      {{ getDiskStatusText() }}
                    </div>
                  </div>
                </div>
              </el-col>
              
              <el-col :span="6">
                <div class="metric-card network">
                  <div class="metric-icon">
                    <el-icon><Monitor /></el-icon>
                  </div>
                  <div class="metric-info">
                    <div class="metric-label">网络状态</div>
                    <div class="metric-value">正常</div>
                    <div class="metric-status normal">运行中</div>
                  </div>
                </div>
              </el-col>
            </el-row>
          </el-card>
        </el-col>
        
        <!-- 告警信息 -->
        <el-col :span="24" style="margin-top: 20px;">
          <el-card>
            <template #header>
              <h3>系统告警</h3>
            </template>
            
            <div v-if="alerts.length === 0" class="no-alerts">
              <el-icon class="success-icon"><SuccessFilled /></el-icon>
              <span>系统运行正常，无告警信息</span>
            </div>
            
            <div v-else class="alerts-container">
              <el-alert
                v-for="alert in alerts"
                :key="alert.timestamp"
                :title="alert.message"
                :type="alert.level === 'critical' ? 'error' : 'warning'"
                :description="`时间: ${formatDate(alert.timestamp)}`"
                show-icon
                class="alert-item"
              />
            </div>
          </el-card>
        </el-col>
        
        <!-- 性能图表 -->
        <el-col :span="12" style="margin-top: 20px;">
          <el-card>
            <template #header>
              <h3>CPU使用率历史</h3>
            </template>
            <div class="chart-container" ref="cpuChart"></div>
          </el-card>
        </el-col>
        
        <el-col :span="12" style="margin-top: 20px;">
          <el-card>
            <template #header>
              <h3>内存使用率历史</h3>
            </template>
            <div class="chart-container" ref="memoryChart"></div>
          </el-card>
        </el-col>
        
        <!-- 进程信息 -->
        <el-col :span="24" style="margin-top: 20px;">
          <el-card>
            <template #header>
              <h3>运行进程 (CPU占用前20)</h3>
            </template>
            
            <el-table :data="processes" v-loading="processLoading" stripe>
              <el-table-column prop="pid" label="PID" width="100" />
              <el-table-column prop="name" label="进程名" />
              <el-table-column prop="cpu_percent" label="CPU %" width="120">
                <template #default="scope">
                  {{ scope.row.cpu_percent?.toFixed(2) || 0 }}%
                </template>
              </el-table-column>
              <el-table-column prop="memory_percent" label="内存 %" width="120">
                <template #default="scope">
                  {{ scope.row.memory_percent?.toFixed(2) || 0 }}%
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100" />
            </el-table>
          </el-card>
        </el-col>
        
        <!-- 系统信息 -->
        <el-col :span="24" style="margin-top: 20px;">
          <el-card>
            <template #header>
              <h3>系统信息</h3>
            </template>
            
            <el-descriptions :column="2" border>
              <el-descriptions-item label="系统平台">
                {{ systemInfo.system?.platform || 'N/A' }}
              </el-descriptions-item>
              <el-descriptions-item label="CPU核心数">
                {{ systemInfo.system?.cpu_count || 'N/A' }}
              </el-descriptions-item>
              <el-descriptions-item label="系统启动时间">
                {{ formatDate(systemInfo.system?.boot_time) }}
              </el-descriptions-item>
              <el-descriptions-item label="总内存">
                {{ formatBytes(systemInfo.memory?.virtual?.total) }}
              </el-descriptions-item>
              <el-descriptions-item label="可用内存">
                {{ formatBytes(systemInfo.memory?.virtual?.available) }}
              </el-descriptions-item>
              <el-descriptions-item label="已用内存">
                {{ formatBytes(systemInfo.memory?.virtual?.used) }}
              </el-descriptions-item>
            </el-descriptions>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Monitor, SuccessFilled } from '@element-plus/icons-vue'
import AppHeader from '@/components/AppHeader.vue'
import request from '@/api/request'

const loading = ref(false)
const processLoading = ref(false)
const autoRefresh = ref(false)
let refreshInterval = null

const realtimeData = ref({})
const alerts = ref([])
const processes = ref([])
const systemInfo = ref({})
const historyData = ref({
  cpu_history: [],
  memory_history: []
})

const formatDate = (dateString) => {
  if (!dateString) return 'N/A'
  return new Date(dateString).toLocaleString('zh-CN')
}

const formatBytes = (bytes) => {
  if (!bytes) return 'N/A'
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(1024))
  return `${(bytes / Math.pow(1024, i)).toFixed(2)} ${sizes[i]}`
}

const getCpuStatus = () => {
  const cpu = realtimeData.value.cpu || 0
  if (cpu > 90) return 'critical'
  if (cpu > 70) return 'warning'
  return 'normal'
}

const getCpuStatusText = () => {
  const cpu = realtimeData.value.cpu || 0
  if (cpu > 90) return '严重'
  if (cpu > 70) return '警告'
  return '正常'
}

const getMemoryStatus = () => {
  const memory = realtimeData.value.memory?.percent || 0
  if (memory > 90) return 'critical'
  if (memory > 70) return 'warning'
  return 'normal'
}

const getMemoryStatusText = () => {
  const memory = realtimeData.value.memory?.percent || 0
  if (memory > 90) return '严重'
  if (memory > 70) return '警告'
  return '正常'
}

const getDiskStatus = () => {
  const disk = realtimeData.value.disk?.percent || 0
  if (disk > 90) return 'critical'
  if (disk > 80) return 'warning'
  return 'normal'
}

const getDiskStatusText = () => {
  const disk = realtimeData.value.disk?.percent || 0
  if (disk > 90) return '严重'
  if (disk > 80) return '警告'
  return '正常'
}

const loadRealtimeData = async () => {
  try {
    const response = await request.get('/monitor/realtime')
    realtimeData.value = response.data
  } catch (error) {
    console.error('加载实时数据失败:', error)
  }
}

const loadAlerts = async () => {
  try {
    const response = await request.get('/monitor/alerts')
    alerts.value = response.data
  } catch (error) {
    console.error('加载告警信息失败:', error)
  }
}

const loadProcesses = async () => {
  processLoading.value = true
  try {
    const response = await request.get('/monitor/processes')
    processes.value = response.data
  } catch (error) {
    console.error('加载进程信息失败:', error)
  } finally {
    processLoading.value = false
  }
}

const loadSystemInfo = async () => {
  try {
    const response = await request.get('/monitor/system-info')
    systemInfo.value = response.data
  } catch (error) {
    console.error('加载系统信息失败:', error)
  }
}

const loadHistoryData = async () => {
  try {
    const response = await request.get('/monitor/history')
    historyData.value = response.data
  } catch (error) {
    console.error('加载历史数据失败:', error)
  }
}

const refreshData = async () => {
  loading.value = true
  try {
    await Promise.all([
      loadRealtimeData(),
      loadAlerts(),
      loadProcesses(),
      loadHistoryData()
    ])
  } catch (error) {
    ElMessage.error('刷新数据失败')
  } finally {
    loading.value = false
  }
}

const toggleAutoRefresh = (enabled) => {
  if (enabled) {
    refreshInterval = setInterval(refreshData, 30000) // 30秒刷新一次
    ElMessage.success('已开启自动刷新')
  } else {
    if (refreshInterval) {
      clearInterval(refreshInterval)
      refreshInterval = null
    }
    ElMessage.info('已关闭自动刷新')
  }
}

onMounted(async () => {
  await loadSystemInfo()
  await refreshData()
})

onUnmounted(() => {
  if (refreshInterval) {
    clearInterval(refreshInterval)
  }
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f5f5;
}

.monitor-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h2 {
  margin: 0;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 15px;
}

.metrics-row {
  margin-top: 20px;
}

.metric-card {
  display: flex;
  align-items: center;
  padding: 20px;
  background: white;
  border-radius: 8px;
  border-left: 4px solid;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.metric-card.cpu {
  border-left-color: #409EFF;
}

.metric-card.memory {
  border-left-color: #67C23A;
}

.metric-card.disk {
  border-left-color: #E6A23C;
}

.metric-card.network {
  border-left-color: #F56C6C;
}

.metric-icon {
  font-size: 32px;
  margin-right: 15px;
  color: #666;
}

.metric-info {
  flex: 1;
}

.metric-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 5px;
}

.metric-value {
  font-size: 28px;
  font-weight: bold;
  color: #333;
  margin-bottom: 5px;
}

.metric-status {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  display: inline-block;
}

.metric-status.normal {
  background: #f0f9ff;
  color: #67C23A;
}

.metric-status.warning {
  background: #fdf6ec;
  color: #E6A23C;
}

.metric-status.critical {
  background: #fef0f0;
  color: #F56C6C;
}

.no-alerts {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #67C23A;
  font-size: 16px;
}

.success-icon {
  font-size: 24px;
  margin-right: 10px;
}

.alerts-container {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.alert-item {
  margin-bottom: 0;
}

.chart-container {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #999;
  background: #fafafa;
  border-radius: 4px;
}
</style>
