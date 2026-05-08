<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import client from '@/api/client'

const route = useRoute()
const router = useRouter()
const isEdit = route.params.id !== undefined

const form = ref({
  title: '',
  slug: '',
  description: '',
  input_desc: '',
  output_desc: '',
  sample_input: '',
  sample_output: '',
  hint: '',
  difficulty: 1,
  time_limit_ms: 1000,
  memory_limit_mb: 256,
  is_published: false,
  tag_ids: [] as number[],
})

const error = ref('')

onMounted(async () => {
  if (isEdit) {
    const res = await client.get(`/problems/${route.params.id}`)
    const p = res.data
    form.value = {
      title: p.title,
      slug: p.slug,
      description: p.description,
      input_desc: p.input_desc,
      output_desc: p.output_desc,
      sample_input: p.sample_input,
      sample_output: p.sample_output,
      hint: p.hint || '',
      difficulty: p.difficulty,
      time_limit_ms: p.time_limit_ms,
      memory_limit_mb: p.memory_limit_mb,
      is_published: p.is_published,
      tag_ids: p.tags.map((t: any) => t.id),
    }
  }
})

async function handleSubmit() {
  error.value = ''
  try {
    if (isEdit) {
      await client.put(`/problems/${route.params.id}`, form.value)
    } else {
      await client.post('/problems', form.value)
    }
    router.push('/admin/problems')
  } catch (e: any) {
    error.value = e.response?.data?.detail || '保存失败'
  }
}
</script>

<template>
  <div class="max-w-4xl mx-auto">
    <h1 class="text-3xl font-bold mb-6">{{ isEdit ? '编辑题目' : '新建题目' }}</h1>

    <form @submit.prevent="handleSubmit" class="space-y-4">
      <div v-if="error" class="text-red-400 text-sm">{{ error }}</div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm text-gray-400 mb-1">标题</label>
          <input v-model="form.title" required class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1">别名</label>
          <input v-model="form.slug" required class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
        </div>
      </div>

      <div>
        <label class="block text-sm text-gray-400 mb-1">描述 (Markdown)</label>
        <textarea v-model="form.description" rows="10" required
          class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white font-mono text-sm"></textarea>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm text-gray-400 mb-1">输入说明</label>
          <textarea v-model="form.input_desc" rows="3" required
            class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white text-sm"></textarea>
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1">输出说明</label>
          <textarea v-model="form.output_desc" rows="3" required
            class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white text-sm"></textarea>
        </div>
      </div>

      <div class="grid grid-cols-2 gap-4">
        <div>
          <label class="block text-sm text-gray-400 mb-1">示例输入</label>
          <textarea v-model="form.sample_input" rows="3" required
            class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white font-mono text-sm"></textarea>
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1">示例输出</label>
          <textarea v-model="form.sample_output" rows="3" required
            class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white font-mono text-sm"></textarea>
        </div>
      </div>

      <div>
        <label class="block text-sm text-gray-400 mb-1">提示</label>
        <input v-model="form.hint" class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
      </div>

      <div class="grid grid-cols-4 gap-4">
        <div>
          <label class="block text-sm text-gray-400 mb-1">难度</label>
          <select v-model="form.difficulty" class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white">
            <option :value="1">简单</option>
            <option :value="2">中等</option>
            <option :value="3">困难</option>
          </select>
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1">时间限制 (ms)</label>
          <input v-model.number="form.time_limit_ms" type="number" class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
        </div>
        <div>
          <label class="block text-sm text-gray-400 mb-1">内存限制 (MB)</label>
          <input v-model.number="form.memory_limit_mb" type="number" class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 text-white" />
        </div>
        <div class="flex items-end">
          <label class="flex items-center gap-2">
            <input v-model="form.is_published" type="checkbox" class="rounded" />
            <span class="text-sm text-gray-400">已发布</span>
          </label>
        </div>
      </div>

      <div class="flex gap-4">
        <button type="submit" class="bg-blue-600 hover:bg-blue-700 px-6 py-2 rounded font-medium">
          {{ isEdit ? '更新' : '创建' }}
        </button>
        <RouterLink to="/admin/problems" class="bg-gray-700 hover:bg-gray-600 px-6 py-2 rounded">取消</RouterLink>
      </div>
    </form>
  </div>
</template>
