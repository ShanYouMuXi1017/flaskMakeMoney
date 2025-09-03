<template>
  <div class="layout">
    <AppHeader />
    <div class="posts-content">
      <el-card>
        <template #header>
          <div class="card-header">
            <h2>文章管理</h2>
            <div class="header-actions">
              <el-button type="primary" @click="createPost">
                <el-icon><Plus /></el-icon>
                新建文章
              </el-button>
              <el-button @click="refreshPosts">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="posts-table">
          <el-table
            v-loading="loading"
            :data="posts"
            style="width: 100%"
            stripe
          >
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="title" label="标题" min-width="200" />
            <el-table-column prop="author.username" label="作者" width="120" />
            <el-table-column label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_published ? 'success' : 'warning'">
                  {{ scope.row.is_published ? '已发布' : '草稿' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="创建时间" width="180">
              <template #default="scope">
                {{ formatDate(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="更新时间" width="180">
              <template #default="scope">
                {{ formatDate(scope.row.updated_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="250" fixed="right">
              <template #default="scope">
                <el-button size="small" @click="viewPost(scope.row)">
                  查看
                </el-button>
                <el-button size="small" @click="editPost(scope.row)">
                  编辑
                </el-button>
                <el-button 
                  v-if="scope.row.is_published"
                  size="small" 
                  type="warning" 
                  @click="unpublishPost(scope.row)"
                >
                  取消发布
                </el-button>
                <el-button 
                  v-else
                  size="small" 
                  type="success" 
                  @click="publishPost(scope.row)"
                >
                  发布
                </el-button>
                <el-button 
                  size="small" 
                  type="danger" 
                  @click="deletePost(scope.row)"
                >
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
          
          <div class="pagination-wrapper">
            <el-pagination
              :current-page="currentPage"
              :page-size="pageSize"
              :page-sizes="[10, 20, 50, 100]"
              :total="total"
              layout="total, sizes, prev, pager, next, jumper"
              @size-change="handleSizeChange"
              @current-change="handleCurrentChange"
            />
          </div>
        </div>
      </el-card>
      
      <!-- 新建/编辑文章对话框 -->
      <el-dialog 
        v-model="postDialogVisible" 
        :title="isEditMode ? '编辑文章' : '新建文章'" 
        width="800px"
        @close="resetForm"
      >
        <el-form :model="postForm" label-width="100px" :rules="postRules" ref="postFormRef">
          <el-form-item label="标题" prop="title">
            <el-input v-model="postForm.title" placeholder="请输入文章标题" />
          </el-form-item>
          <el-form-item label="内容" prop="content">
            <el-input 
              v-model="postForm.content" 
              type="textarea" 
              :rows="10"
              placeholder="请输入文章内容"
            />
          </el-form-item>
          <el-form-item label="发布状态">
            <el-switch 
              v-model="postForm.is_published"
              active-text="发布"
              inactive-text="草稿"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="postDialogVisible = false">取消</el-button>
            <el-button type="primary" @click="savePost" :loading="saveLoading">
              {{ isEditMode ? '更新' : '创建' }}
            </el-button>
          </span>
        </template>
      </el-dialog>
      
      <!-- 查看文章对话框 -->
      <el-dialog v-model="viewDialogVisible" title="查看文章" width="800px">
        <div class="post-view">
          <h3>{{ viewPostData.title }}</h3>
          <div class="post-meta">
            <span>作者：{{ viewPostData.author?.username }}</span>
            <span>状态：
              <el-tag :type="viewPostData.is_published ? 'success' : 'warning'">
                {{ viewPostData.is_published ? '已发布' : '草稿' }}
              </el-tag>
            </span>
            <span>创建时间：{{ formatDate(viewPostData.created_at) }}</span>
          </div>
          <div class="post-content">
            {{ viewPostData.content }}
          </div>
        </div>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh } from '@element-plus/icons-vue'
import AppHeader from '@/components/AppHeader.vue'
import request from '@/api/request'

const loading = ref(false)
const saveLoading = ref(false)
const posts = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const postDialogVisible = ref(false)
const viewDialogVisible = ref(false)
const isEditMode = ref(false)
const postFormRef = ref()

const postForm = ref({
  id: null,
  title: '',
  content: '',
  is_published: false
})

const viewPostData = ref({})

const postRules = {
  title: [
    { required: true, message: '请输入文章标题', trigger: 'blur' },
    { min: 1, max: 200, message: '标题长度在 1 到 200 个字符', trigger: 'blur' }
  ],
  content: [
    { required: true, message: '请输入文章内容', trigger: 'blur' },
    { min: 10, message: '内容长度至少10个字符', trigger: 'blur' }
  ]
}

const formatDate = (dateString) => {
  if (!dateString) return '暂无'
  return new Date(dateString).toLocaleString('zh-CN')
}

const loadPosts = async () => {
  loading.value = true
  try {
    const response = await request.get('/api/admin/posts', {
      params: {
        page: currentPage.value,
        per_page: pageSize.value
      }
    })
    
    posts.value = response.data.items
    total.value = response.data.pagination?.total || 0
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

const createPost = () => {
  isEditMode.value = false
  resetForm()
  postDialogVisible.value = true
}

const editPost = (post) => {
  isEditMode.value = true
  postForm.value = {
    id: post.id,
    title: post.title,
    content: post.content,
    is_published: post.is_published
  }
  postDialogVisible.value = true
}

const viewPost = (post) => {
  viewPostData.value = post
  viewDialogVisible.value = true
}

const savePost = async () => {
  if (!postFormRef.value) return
  
  try {
    await postFormRef.value.validate()
  } catch {
    return
  }
  
  saveLoading.value = true
  try {
    const postData = {
      title: postForm.value.title,
      content: postForm.value.content,
      is_published: postForm.value.is_published
    }
    
    if (isEditMode.value) {
      await request.put(`/api/posts/${postForm.value.id}`, postData)
      ElMessage.success('文章更新成功')
    } else {
      await request.post('/api/posts', postData)
      ElMessage.success('文章创建成功')
    }
    
    postDialogVisible.value = false
    loadPosts()
  } catch (error) {
    ElMessage.error(error.message || '保存文章失败')
  } finally {
    saveLoading.value = false
  }
}

const deletePost = async (post) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文章 "${post.title}" 吗？此操作不可恢复。`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await request.delete(`/api/posts/${post.id}`)
    ElMessage.success('文章已删除')
    loadPosts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '删除文章失败')
    }
  }
}

const publishPost = async (post) => {
  try {
    await request.post(`/api/admin/posts/${post.id}/publish`)
    ElMessage.success('文章已发布')
    loadPosts()
  } catch (error) {
    ElMessage.error(error.message || '发布文章失败')
  }
}

const unpublishPost = async (post) => {
  try {
    await request.post(`/api/admin/posts/${post.id}/unpublish`)
    ElMessage.success('文章已取消发布')
    loadPosts()
  } catch (error) {
    ElMessage.error(error.message || '取消发布失败')
  }
}

const resetForm = () => {
  postForm.value = {
    id: null,
    title: '',
    content: '',
    is_published: false
  }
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

.header-actions {
  display: flex;
  gap: 10px;
}

.posts-table {
  margin-top: 20px;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

.post-view h3 {
  margin: 0 0 15px 0;
  color: #333;
}

.post-meta {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
  font-size: 14px;
  color: #666;
}

.post-content {
  line-height: 1.6;
  white-space: pre-wrap;
  background: #fff;
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 4px;
  min-height: 200px;
}
</style>
