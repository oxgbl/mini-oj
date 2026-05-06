<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')

async function handleLogin() {
  error.value = ''
  try {
    await auth.login(username.value, password.value)
    router.push('/problems')
  } catch (e: any) {
    error.value = e.response?.data?.detail || 'Login failed'
  }
}
</script>

<template>
  <div class="max-w-md mx-auto mt-20">
    <h1 class="text-3xl font-bold mb-6 text-center">Login</h1>
    <form @submit.prevent="handleLogin" class="bg-gray-800 p-6 rounded-lg space-y-4">
      <div v-if="error" class="text-red-400 text-sm">{{ error }}</div>
      <div>
        <label class="block text-sm text-gray-400 mb-1">Username</label>
        <input v-model="username" type="text" required
          class="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500" />
      </div>
      <div>
        <label class="block text-sm text-gray-400 mb-1">Password</label>
        <input v-model="password" type="password" required
          class="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500" />
      </div>
      <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 py-2 rounded font-medium">
        Login
      </button>
      <p class="text-sm text-gray-400 text-center">
        Don't have an account? <RouterLink to="/register" class="text-blue-400 hover:underline">Register</RouterLink>
      </p>
    </form>
  </div>
</template>
