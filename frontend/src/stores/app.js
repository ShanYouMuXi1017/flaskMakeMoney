import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 状态
  const loading = ref(false)
  const sidebarCollapsed = ref(false)
  const theme = ref(localStorage.getItem('theme') || 'light')

  // 动作
  const setLoading = (state) => {
    loading.value = state
  }

  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  const setTheme = (newTheme) => {
    theme.value = newTheme
    localStorage.setItem('theme', newTheme)
    document.documentElement.setAttribute('data-theme', newTheme)
  }

  // 初始化主题
  document.documentElement.setAttribute('data-theme', theme.value)

  return {
    // 状态
    loading,
    sidebarCollapsed,
    theme,
    
    // 动作
    setLoading,
    toggleSidebar,
    setTheme
  }
})
