<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { problemsApi } from '@/api/problems'
import type { ProblemListItem } from '@/types/api'

const recentProblems = ref<ProblemListItem[]>([])

onMounted(async () => {
  const res = await problemsApi.list({ page: 1, size: 5 })
  recentProblems.value = res.data.items
})

function difficultyLabel(d: number) {
  return d === 1 ? 'Easy' : d === 2 ? 'Medium' : 'Hard'
}

function difficultyColor(d: number) {
  return d === 1 ? 'text-green-400' : d === 2 ? 'text-yellow-400' : 'text-red-400'
}
</script>

<template>
  <div>
    <div class="text-center py-16">
      <h1 class="text-5xl font-bold mb-4">Mini <span class="text-blue-400">OJ</span></h1>
      <p class="text-xl text-gray-400 mb-8">Practice coding problems, improve your skills</p>
      <RouterLink to="/problems" class="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg text-lg font-medium">
        Start Coding
      </RouterLink>
    </div>

    <div class="mt-12">
      <h2 class="text-2xl font-bold mb-4">Recent Problems</h2>
      <div class="bg-gray-800 rounded-lg overflow-hidden">
        <table class="w-full">
          <thead>
            <tr class="border-b border-gray-700 text-left text-sm text-gray-400">
              <th class="px-4 py-3">#</th>
              <th class="px-4 py-3">Title</th>
              <th class="px-4 py-3">Difficulty</th>
              <th class="px-4 py-3">Acceptance</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in recentProblems" :key="p.id" class="border-b border-gray-700 hover:bg-gray-750">
              <td class="px-4 py-3 text-gray-500">{{ p.id }}</td>
              <td class="px-4 py-3">
                <RouterLink :to="`/problems/${p.id}`" class="text-blue-400 hover:underline">{{ p.title }}</RouterLink>
              </td>
              <td class="px-4 py-3">
                <span :class="difficultyColor(p.difficulty)">{{ difficultyLabel(p.difficulty) }}</span>
              </td>
              <td class="px-4 py-3 text-gray-400">
                {{ p.total_submitted > 0 ? Math.round(p.total_accepted / p.total_submitted * 100) : 0 }}%
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
