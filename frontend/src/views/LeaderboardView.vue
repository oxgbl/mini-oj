<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { leaderboardApi } from '@/api/leaderboard'
import type { LeaderboardEntry } from '@/types/api'

const entries = ref<LeaderboardEntry[]>([])
const page = ref(1)

async function loadLeaderboard() {
  const res = await leaderboardApi.list({ page: page.value, size: 50 })
  entries.value = res.data
}

onMounted(loadLeaderboard)
</script>

<template>
  <div>
    <h1 class="text-3xl font-bold mb-6">Leaderboard</h1>

    <div class="bg-gray-800 rounded-lg overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-700 text-left text-sm text-gray-400">
            <th class="px-4 py-3 w-16">Rank</th>
            <th class="px-4 py-3">User</th>
            <th class="px-4 py-3 w-32">Solved</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="e in entries" :key="e.user_id" class="border-b border-gray-700 hover:bg-gray-750">
            <td class="px-4 py-3 font-medium">
              <span v-if="e.rank <= 3" class="text-yellow-400">#{{ e.rank }}</span>
              <span v-else class="text-gray-500">#{{ e.rank }}</span>
            </td>
            <td class="px-4 py-3">{{ e.username }}</td>
            <td class="px-4 py-3 text-green-400 font-medium">{{ e.solved_count }}</td>
          </tr>
          <tr v-if="entries.length === 0">
            <td colspan="3" class="px-4 py-8 text-center text-gray-500">No entries yet</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="flex justify-center gap-2 mt-6">
      <button @click="page = Math.max(1, page - 1); loadLeaderboard()" :disabled="page <= 1"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">Prev</button>
      <span class="px-3 py-1 text-gray-400">Page {{ page }}</span>
      <button @click="page++; loadLeaderboard()" :disabled="entries.length < 50"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">Next</button>
    </div>
  </div>
</template>
