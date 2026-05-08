<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { submissionsApi } from '@/api/submissions'
import type { SubmissionListItem } from '@/types/api'

const submissions = ref<SubmissionListItem[]>([])
const total = ref(0)
const page = ref(1)

async function loadSubmissions() {
  const res = await submissionsApi.list({ page: page.value, size: 20 })
  submissions.value = res.data.items
  total.value = res.data.total
}

onMounted(loadSubmissions)

function statusColor(s: string) {
  if (s === 'accepted') return 'text-green-400'
  if (s === 'pending' || s === 'compiling' || s === 'running') return 'text-yellow-400'
  return 'text-red-400'
}

function statusLabel(s: string): string {
  const map: Record<string, string> = {
    accepted: '通过',
    wrong_answer: '答案错误',
    compile_error: '编译错误',
    runtime_error: '运行错误',
    time_limit_exceeded: '超时',
    memory_limit_exceeded: '超内存',
    pending: '等待中',
    compiling: '编译中',
    running: '运行中',
    internal_error: '内部错误',
  }
  return map[s] || s
}

function formatTime(iso: string) {
  return new Date(iso).toLocaleString()
}
</script>

<template>
  <div>
    <h1 class="text-3xl font-bold mb-6">我的提交</h1>

    <div class="bg-gray-800 rounded-lg overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-700 text-left text-sm text-gray-400">
            <th class="px-4 py-3">题目</th>
            <th class="px-4 py-3">语言</th>
            <th class="px-4 py-3">状态</th>
            <th class="px-4 py-3">耗时</th>
            <th class="px-4 py-3">内存</th>
            <th class="px-4 py-3">用例</th>
            <th class="px-4 py-3">提交时间</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in submissions" :key="s.id" class="border-b border-gray-700 hover:bg-gray-750">
            <td class="px-4 py-3">
              <RouterLink :to="`/problems/${s.problem_id}`" class="text-blue-400 hover:underline">
                #{{ s.problem_id }}
              </RouterLink>
            </td>
            <td class="px-4 py-3 text-gray-400 uppercase text-sm">{{ s.language }}</td>
            <td class="px-4 py-3">
              <span :class="statusColor(s.status)" class="text-sm font-medium">
                {{ statusLabel(s.status) }}
              </span>
            </td>
            <td class="px-4 py-3 text-gray-400 text-sm">
              {{ s.exec_time_ms !== null ? s.exec_time_ms + 'ms' : '-' }}
            </td>
            <td class="px-4 py-3 text-gray-400 text-sm">
              {{ s.memory_used_kb !== null ? Math.round(s.memory_used_kb / 1024) + 'MB' : '-' }}
            </td>
            <td class="px-4 py-3 text-gray-400 text-sm">{{ s.test_cases_passed }}/{{ s.test_cases_total }}</td>
            <td class="px-4 py-3 text-gray-500 text-sm">{{ formatTime(s.created_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="flex justify-center gap-2 mt-6">
      <button @click="page = Math.max(1, page - 1); loadSubmissions()" :disabled="page <= 1"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">上一页</button>
      <span class="px-3 py-1 text-gray-400">第 {{ page }} 页</span>
      <button @click="page++; loadSubmissions()" :disabled="submissions.length < 20"
        class="px-3 py-1 rounded bg-gray-700 hover:bg-gray-600 disabled:opacity-50">下一页</button>
    </div>
  </div>
</template>
