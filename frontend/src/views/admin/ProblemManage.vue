<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { problemsApi } from '@/api/problems'
import type { ProblemListItem } from '@/types/api'

const problems = ref<ProblemListItem[]>([])
const total = ref(0)
const page = ref(1)

async function loadProblems() {
  const res = await problemsApi.list({ page: page.value, size: 50 })
  problems.value = res.data.items
  total.value = res.data.total
}

onMounted(loadProblems)

function difficultyLabel(d: number) {
  return d === 1 ? '简单' : d === 2 ? '中等' : '困难'
}

function difficultyColor(d: number) {
  return d === 1 ? 'text-green-400' : d === 2 ? 'text-yellow-400' : 'text-red-400'
}
</script>

<template>
  <div>
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-3xl font-bold">管理题目</h1>
      <RouterLink to="/admin/problems/new" class="bg-blue-600 hover:bg-blue-700 px-4 py-2 rounded text-sm font-medium">
        新建题目
      </RouterLink>
    </div>

    <div class="bg-gray-800 rounded-lg overflow-hidden">
      <table class="w-full">
        <thead>
          <tr class="border-b border-gray-700 text-left text-sm text-gray-400">
            <th class="px-4 py-3">#</th>
            <th class="px-4 py-3">标题</th>
            <th class="px-4 py-3">难度</th>
            <th class="px-4 py-3">已发布</th>
            <th class="px-4 py-3">提交记录</th>
            <th class="px-4 py-3">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in problems" :key="p.id" class="border-b border-gray-700 hover:bg-gray-750">
            <td class="px-4 py-3 text-gray-500">{{ p.id }}</td>
            <td class="px-4 py-3">{{ p.title }}</td>
            <td class="px-4 py-3">
              <span :class="difficultyColor(p.difficulty)">{{ difficultyLabel(p.difficulty) }}</span>
            </td>
            <td class="px-4 py-3">
              <span :class="p.is_published ? 'text-green-400' : 'text-gray-500'">
                {{ p.is_published ? '是' : '否' }}
              </span>
            </td>
            <td class="px-4 py-3 text-gray-400">{{ p.total_submitted }}</td>
            <td class="px-4 py-3">
              <RouterLink :to="`/admin/problems/${p.id}/edit`" class="text-blue-400 hover:underline text-sm">编辑</RouterLink>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
