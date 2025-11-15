import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, register as apiRegister, getCurrentUser } from '@/api/auth'
import { getProfile } from '@/api/profile'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('access_token') || null)
  const user = ref(JSON.parse(localStorage.getItem('user_data')) || null)

  const isAuthenticated = computed(() => !!token.value)
  const userRole = computed(() => user.value?.role || null)
  const userId = computed(() => user.value?.user_id || null)

  const fetchUser = async () => {
    if (token.value) {
      try {
        const profile = await getProfile()
        // getCurrentUser returns the basic user object (contains role, user_id, email)
        const currentUser = await getCurrentUser()
        // Merge user and profile into a single object stored in the auth store
        user.value = { ...currentUser, profile }
        localStorage.setItem('user_data', JSON.stringify(user.value))
      } catch (error) {
        console.error('Failed to fetch user profile:', error)
        logout() // Logout if profile fetch fails
      }
    }
  }

  const login = async (email, password) => {
    try {
      const response = await apiLogin(email, password)
      const accessToken = response.access_token
      token.value = accessToken
      localStorage.setItem('access_token', accessToken)
      
      // After getting token, fetch user profile
      await fetchUser()
      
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

  // Fetch user on initial store load if token exists
  if (token.value && !user.value) {
    fetchUser()
  }

  return {
    token,
    user,
    isAuthenticated,
    userRole,
    userId,
    login,
    register,
    logout,
    fetchUser
  }
})
