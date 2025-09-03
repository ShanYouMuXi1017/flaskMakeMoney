import api from './request'

// 认证相关API
export const authAPI = {
  // 用户登录
  login(data) {
    return api.post('/auth/login', data)
  },

  // 用户注册
  register(data) {
    return api.post('/auth/register', data)
  },

  // 获取当前用户信息
  getCurrentUser() {
    return api.get('/auth/me')
  },

  // 修改密码
  changePassword(data) {
    return api.post('/auth/change-password', data)
  },

  // 登出
  logout() {
    return api.post('/auth/logout')
  }
}

// 用户相关API
export const userAPI = {
  // 获取用户列表
  getUsers(params) {
    return api.get('/users', { params })
  }
}

// 系统相关API
export const systemAPI = {
  // 健康检查
  healthCheck() {
    return api.get('/health')
  }
}
