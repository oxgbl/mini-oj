<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { problemsApi } from '@/api/problems'
import type { ProblemListItem } from '@/types/api'

const problems = ref<ProblemListItem[]>([])
const total = ref(0)
const page = ref(1)
const difficulty = ref<number | undefined>(undefined)
const search = ref('')

async function loadProblems() {
  const res = await problemsApi.list({
    page: page.value,
    size: 20,
    difficulty: difficulty.value,
    q: search.value || undefined,
  })
  problems.value = res.data.items
  total.value = res.data.total
}

onMounted(loadProblems)
watch([page, difficulty], loadProblems)

function difficultyLabel(d: number) {
  return d === 1 ? 'Easy' : d === 2 ? 'Medium' : 'Hard'
}

function difficultyColor(d: number) {
  return d === 1 ? 'text-green-400' : d === 2 ? 'text-yellow-400' : 'text-red-400'
}

function handleSearch() {
  page.value = 1
  loadProblems()
}
</script>

<template>
  <div>
    <h1 class="text-3xl font-bold mb-6">Problems</h1>

    <div class="flex gap-4 mb-6">
      <input v-model="search" @keyup.enter="handleSearch" placeholder="Search problems..."
        class="bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white focus:outline-none focus:border-blue-500 flex-1" />
      <select v-model="difficulty" class="bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white">
        <option :value="undefined">All Difficulties</option>
        <option :value="1">Easy</option>
        <option :value="2">Medium</option>
        <option :value="3">Hard</option>
      </select>
    </div>

    <div class="bg-gray-800 rounded-lg overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-700 text-left text-sm text-gray-400">
            <th class="px-4 py-3 w-12">#</th>
            <th class="px-4 py-3">Title</th>
            <th class="px-4 py-3 w-24">Difficulty</th>
            <th class="px-4 py-3 w-28">Acceptance</th>
            <th class="px-4 py-3">Tags</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in problems" :key="p.id" class="border-b border-gray-700 hover:bg-gray-750">
            <td class="px-4 py-3 text-gray-500">{{ p.id }}</td>
            <td class="px-4 py-3">
              <RouterLink :to="`/problems/${p.id}`" class="text-blue-400 hover:underline">{{ p.title }}</RouterLink>
            </td>
            <td class="px-4 py-3">
              <span :class="difficultyColor(p.difficulty)" class="font-medium">{{ difficultyLabel(p.difficulty) }}</span>
            </td>
            <td class="px-4 py-3 text-gray-400">
              {{ p.total_submitted > 0 ? Math.round(p.total_accepted / p.total_submitted * 100) : 0 }}%
            </td>
            <td class="px-4 py-3">
              <span v-for="tag in p.tags" :key="tag.id"
                class="inline-block bg-gray-700 text-gray-300 text-xs px-2 py-1 rounded mr-1">
                {{ tag.name }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="flex justify-center gap-2 mt-6">
      <button @click="page = Math.max(1, page - 1)" :disabled="page <= 1"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">Prev</button>
      <span class="px-3 py-1 text-gray-400">Page {{ page }} of {{ Math.ceil(total / 20) }}</span>
      <button @click="page++" :disabled="page >= Math.ceil(total / 20)"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">Next</button>
    </div>
  </div>
</template>
