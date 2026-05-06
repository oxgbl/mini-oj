<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<template>
  <header class="bg-gray-800 border-b border-gray-700">
    <div class="max-w-7xl mx-auto px-4 h-14 flex items-center justify-between">
      <div class="flex items-center gap-6">
        <RouterLink to="/" class="text-xl font-bold text-blue-400">Mini OJ</RouterLink>
        <nav class="flex gap-4 text-sm">
          <RouterLink to="/problems" class="text-gray-300 hover:text-white">Problems</RouterLink>
          <RouterLink to="/leaderboard" class="text-gray-300 hover:text-white">Leaderboard</RouterLink>
          <RouterLink v-if="auth.isAuthenticated" to="/submissions" class="text-gray-300 hover:text-white">Submissions</RouterLink>
        </nav>
      </div>
      <div class="flex items-center gap-4">
        <template v-if="auth.isAuthenticated">
          <span class="text-sm text-gray-400">{{ auth.user?.username }}</span>
          <button @click="handleLogout" class="text-sm text-gray-400 hover:text-white">Logout</button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="text-sm text-gray-300 hover:text-white">Login</RouterLink>
          <RouterLink to="/register" class="text-sm bg-blue-600 hover:bg-blue-700 px-3 py-1 rounded">Register</RouterLink>
        </template>
      </div>
    </div>
  </header>
</template>
