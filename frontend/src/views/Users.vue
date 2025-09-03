<template>
  <div class="layout">
    <AppHeader />
    <div class="users-content">
      <el-card>
        <template #header>
          <div class="card-header">
            <h2>用户管理</h2>
            <el-button type="primary" @click="refreshUsers">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </div>
        </template>
        
        <div class="users-table">
          <el-table
            v-loading="loading"
            :data="users"
            style="width: 100%"
            stripe
          >
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="email" label="邮箱" />
            <el-table-column label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                  {{ scope.row.is_active ? '活跃' : '禁用' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="角色" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.is_admin ? 'warning' : 'info'">
                  {{ scope.row.is_admin ? '管理员' : '用户' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="注册时间" width="180">
              <template #default="scope">
                {{ formatDate(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="最后登录" width="180">
              <template #default="scope">
                {{ formatDate(scope.row.last_login) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="scope">
                <el-button size="small" @click="editUser(scope.row)">
                  编辑
                </el-button>
                <el-button 
                  v-if="scope.row.is_active" 
                  size="small" 
                  type="warning" 
                  @click="deactivateUser(scope.row)"
                >
                  禁用
                </el-button>
                <el-button 
                  v-else 
                  size="small" 
                  type="success" 
                  @click="activateUser(scope.row)"
                >
                  激活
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
      
      <!-- 编辑用户对话框 -->
      <el-dialog v-model="editDialogVisible" title="编辑用户" width="500px">
        <el-form :model="editForm" label-width="100px" :rules="editRules" ref="editFormRef">
          <el-form-item label="用户名" prop="username">
            <el-input v-model="editForm.username" />
          </el-form-item>
          <el-form-item label="邮箱" prop="email">
            <el-input v-model="editForm.email" />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input 
              v-model="editForm.password" 
              type="password" 
              placeholder="留空则不修改密码"
              show-password
            />
          </el-form-item>
          <el-form-item label="管理员权限">
            <el-switch v-model="editForm.is_admin" />
          </el-form-item>
          <el-form-item label="账户状态">
            <el-switch 
              v-model="editForm.is_active"
              active-text="活跃"
              inactive-text="禁用"
            />
          </el-form-item>
        </el-form>
        <template #footer>
          <span class="dialog-footer">
            <el-button @click="editDialogVisible = false">取消</el-button>
            <el-button type="primary" @click="updateUser" :loading="updateLoading">
              确定
            </el-button>
          </span>
        </template>
      </el-dialog>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { userAPI } from '@/api'
import AppHeader from '@/components/AppHeader.vue'
import request from '@/api/request'

const loading = ref(false)
const updateLoading = ref(false)
const users = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const editDialogVisible = ref(false)
const editFormRef = ref()

const editForm = ref({
  id: null,
  username: '',
  email: '',
  password: '',
  is_admin: false,
  is_active: true
})

const editRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在 3 到 20 个字符', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱地址', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

const formatDate = (dateString) => {
  if (!dateString) return '暂无'
  return new Date(dateString).toLocaleString('zh-CN')
}

const loadUsers = async () => {
  loading.value = true
  try {
    const response = await request.get('/admin/users', {
      params: {
        page: currentPage.value,
        per_page: pageSize.value
      }
    })
    
    users.value = response.data.items
    total.value = response.data.pagination?.total || 0
  } catch (error) {
    ElMessage.error('加载用户列表失败')
    console.error('加载用户失败:', error)
  } finally {
    loading.value = false
  }
}

const refreshUsers = () => {
  loadUsers()
}

const editUser = (user) => {
  editForm.value = {
    id: user.id,
    username: user.username,
    email: user.email,
    password: '',
    is_admin: user.is_admin,
    is_active: user.is_active
  }
  editDialogVisible.value = true
}

const updateUser = async () => {
  if (!editFormRef.value) return
  
  try {
    await editFormRef.value.validate()
  } catch {
    return
  }
  
  updateLoading.value = true
  try {
    const updateData = {
      username: editForm.value.username,
      email: editForm.value.email,
      is_admin: editForm.value.is_admin,
      is_active: editForm.value.is_active
    }
    
    if (editForm.value.password) {
      updateData.password = editForm.value.password
    }
    
    await request.put(`/admin/users/${editForm.value.id}`, updateData)
    ElMessage.success('用户更新成功')
    editDialogVisible.value = false
    loadUsers()
  } catch (error) {
    ElMessage.error(error.message || '更新用户失败')
  } finally {
    updateLoading.value = false
  }
}

const deactivateUser = async (user) => {
  try {
    await ElMessageBox.confirm(
      `确定要禁用用户 "${user.username}" 吗？禁用后该用户将无法登录系统。`,
      '确认禁用',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    await request.delete(`/admin/users/${user.id}`)
    ElMessage.success('用户已禁用')
    loadUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.message || '禁用用户失败')
    }
  }
}

const activateUser = async (user) => {
  try {
    await request.post(`/admin/users/${user.id}/activate`)
    ElMessage.success('用户已激活')
    loadUsers()
  } catch (error) {
    ElMessage.error(error.message || '激活用户失败')
  }
}

const handleSizeChange = (newSize) => {
  pageSize.value = newSize
  currentPage.value = 1
  loadUsers()
}

const handleCurrentChange = (newPage) => {
  currentPage.value = newPage
  loadUsers()
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: #f5f5f5;
}

.users-content {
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

.users-table {
  margin-top: 20px;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>
