import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')
  const isAuthenticated = computed(() => !!token.value)
  
  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
    api.defaults.headers.common['Authorization'] = `Bearer ${newToken}`
  }
  
  const login = async (username, password) => {
    try {
      const response = await api.post('/auth/login', {
        username,
        password
      })
      const { access_token, user: userData } = response.data
      setToken(access_token)
      user.value = userData
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || '登录失败' }
    }
  }
  
  const register = async (username, password, email) => {
    try {
      await api.post('/auth/register', {
        username,
        password,
        email
      })
      return { success: true }
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || '注册失败' }
    }
  }
  
  const logout = () => {
    token.value = ''
    user.value = null
    delete api.defaults.headers.common['Authorization']
    localStorage.removeItem('token')
  }
  
  return {
    user,
    token,
    isAuthenticated,
    setToken,
    login,
    register,
    logout
  }
})
