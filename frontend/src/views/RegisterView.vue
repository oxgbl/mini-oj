<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const username = ref('')
const email = ref('')
const password = ref('')
const error = ref('')

async function handleRegister() {
  error.value = ''
  try {
    await auth.register(username.value, email.value, password.value)
    await auth.login(username.value, password.value)
    router.push('/problems')
  } catch (e: any) {
    error.value = e.response?.data?.detail || 'Registration failed'
  }
}
</script>

<template>
  <div class="max-w-md mx-auto mt-20">
    <h1 class="text-3xl font-bold mb-6 text-center">Register</h1>
    <form @submit.prevent="handleRegister" class="bg-gray-800 p-6 rounded-lg space-y-4">
      <div v-if="error" class="text-red-400 text-sm">{{ error }}</div>
      <div>
        <label class="block text-sm text-gray-400 mb-1">Username</label>
        <input v-model="username" type="text" required
          class="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500" />
      </div>
      <div>
        <label class="block text-sm text-gray-400 mb-1">Email</label>
        <input v-model="email" type="email" required
          class="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500" />
      </div>
      <div>
        <label class="block text-sm text-gray-400 mb-1">Password</label>
        <input v-model="password" type="password" required minlength="6"
          class="w-full bg-gray-700 border border-gray-600 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500" />
      </div>
      <button type="submit" class="w-full bg-blue-600 hover:bg-blue-700 py-2 rounded font-medium">
        Register
      </button>
      <p class="text-sm text-gray-400 text-center">
        Already have an account? <RouterLink to="/login" class="text-blue-400 hover:underline">Login</RouterLink>
      </p>
    </form>
  </div>
</template>
