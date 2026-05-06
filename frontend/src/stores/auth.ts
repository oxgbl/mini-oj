import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'
import type { UserResponse } from '@/types/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<UserResponse | null>(null)
  const isAuthenticated = computed(() => !!localStorage.getItem('access_token'))

  async function login(username: string, password: string) {
    const res = await authApi.login(username, password)
    localStorage.setItem('access_token', res.data.access_token)
    localStorage.setItem('refresh_token', res.data.refresh_token)
    await fetchUser()
  }

  async function register(username: string, email: string, password: string) {
    await authApi.register(username, email, password)
  }

  async function fetchUser() {
    try {
      const res = await authApi.getMe()
      user.value = res.data
    } catch {
      user.value = null
    }
  }

  function logout() {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    user.value = null
  }

  // Init: fetch user if token exists
  if (isAuthenticated.value) {
    fetchUser()
  }

  return { user, isAuthenticated, login, register, fetchUser, logout }
})
