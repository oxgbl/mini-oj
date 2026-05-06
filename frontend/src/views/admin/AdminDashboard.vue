<script setup lang="ts">
import { ref, onMounted } from 'vue'
import client from '@/api/client'

const stats = ref({ problems: 0, users: 0, submissions: 0 })

onMounted(async () => {
  // Simple stats - in a real app you'd have a dedicated endpoint
  try {
    const res = await client.get('/problems', { params: { size: 1 } })
    stats.value.problems = res.data.total
  } catch {}
})
</script>

<template>
  <div>
    <h1 class="text-3xl font-bold mb-6">Admin Dashboard</h1>

    <div class="grid grid-cols-3 gap-6 mb-8">
      <div class="bg-gray-800 rounded-lg p-6">
        <h3 class="text-gray-400 text-sm mb-1">Total Problems</h3>
        <p class="text-3xl font-bold">{{ stats.problems }}</p>
      </div>
    </div>

    <div class="flex gap-4">
      <RouterLink to="/admin/problems" class="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded">
        Manage Problems
      </RouterLink>
      <RouterLink to="/admin/problems/new" class="bg-green-600 hover:bg-green-700 px-4 py-2 rounded">
        New Problem
      </RouterLink>
    </div>
  </div>
</template>
