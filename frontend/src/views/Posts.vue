<template>
  <div class="layout">
    <AppHeader />
    <div class="posts-content">
      <el-card>
        <template #header>
          <div class="card-header">
            <h2>文章列表</h2>
            <el-button type="primary" @click="refreshPosts">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </template>
        
        <div class="posts-list">
          <div v-if="loading" class="loading-wrapper">
            <el-skeleton :rows="5" animated />
          </div>
          
          <div v-else-if="posts.length === 0" class="empty-wrapper">
            <el-empty description="暂无文章" />
          </div>
          
          <div v-else class="posts-grid">
            <el-card
              v-for="post in posts"
              :key="post.id"
              class="post-card"
              shadow="hover"
            >
              <template #header>
                <div class="post-header">
                  <h3>{{ post.title }}</h3>
                  <el-tag v-if="post.is_published" type="success">已发布</el-tag>
                  <el-tag v-else type="info">草稿</el-tag>
                </div>
              </template>
              
              <div class="post-content">
                <p>{{ truncateText(post.content, 100) }}</p>
              </div>
              
              <div class="post-meta">
                <div class="author">
                  <el-icon><User /></el-icon>
                  {{ post.author }}
                </div>
                <div class="date">
                  <el-icon><Clock /></el-icon>
                  {{ formatDate(post.created_at) }}
                </div>
              </div>
            </el-card>
          </div>
          
          <div class="pagination-wrapper">
            <el-pagination
              :current-page="currentPage"
              :page-size="pageSize"
              :page-sizes="[6, 12, 24, 48]"
              :total="total"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, User, Clock } from '@element-plus/icons-vue'
import { postAPI } from '@/api'
import AppHeader from '@/components/AppHeader.vue'

const loading = ref(false)
const posts = ref([])
const currentPage = ref(1)
const pageSize = ref(6)
const total = ref(0)

const formatDate = (dateString) => {
  if (!dateString) return '暂无'
  return new Date(dateString).toLocaleDateString('zh-CN')
}

const truncateText = (text, maxLength) => {
  if (!text) return ''
  return text.length > maxLength ? text.substring(0, maxLength) + '...' : text
}

const loadPosts = async () => {
  loading.value = true
  try {
    const response = await postAPI.getPosts({
      page: currentPage.value,
      per_page: pageSize.value
    })
    
    posts.value = response.data.items
    total.value = response.data.pagination.total
  } catch (error) {
    ElMessage.error('加载文章列表失败')
    console.error('加载文章失败:', error)
  } finally {
    loading.value = false
  }
}

const refreshPosts = () => {
  loadPosts()
}

const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  currentPage.value = 1
  loadPosts()
}

const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  loadPosts()
}

onMounted(() => {
  loadPosts()
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f5f5;
}

.posts-content {
  max-width: 1200px;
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

.posts-list {
  margin-top: 20px;
}

.loading-wrapper,
.empty-wrapper {
  padding: 40px 0;
}

.posts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.post-card {
  height: 300px;
  display: flex;
  flex-direction: column;
}

.post-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.post-header h3 {
  margin: 0;
  color: #333;
  font-size: 16px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  margin-right: 10px;
}

.post-content {
  flex: 1;
  margin: 15px 0;
}

.post-content p {
  color: #666;
  line-height: 1.6;
  margin: 0;
}

.post-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #999;
  border-top: 1px solid #f0f0f0;
  padding-top: 10px;
}

.author,
.date {
  display: flex;
  align-items: center;
  gap: 4px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
