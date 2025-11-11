import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, register as apiRegister } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('access_token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user_data')) || null)

  const isAuthenticated = computed(() => !!token.value)
  const userRole = computed(() => user.value?.role || null)

  const login = async (email, password) => {
    try {
      const response = await apiLogin(email, password)
      const accessToken = response.data.access_token
      token.value = accessToken
      localStorage.setItem('access_token', accessToken)
      
      // 簡化：直接儲存用戶 email，實際應該從後端取得完整用戶資料
      user.value = { email }
      localStorage.setItem('user_data', JSON.stringify(user.value))
      
      return true
    } catch (error) {
      console.error('Login failed:', error)
      return false
    }
  }

  const register = async (email, password, role) => {
    try {
      await apiRegister(email, password, role)
      return true
    } catch (error) {
      console.error('Registration failed:', error)
      return false
    }
  }

  const logout = () => {
    token.value = null
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user_data')
  }

  return {
    token,
    user,
    isAuthenticated,
    userRole,
    login,
    register,
    logout
  }
})
