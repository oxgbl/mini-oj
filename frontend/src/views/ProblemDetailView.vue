<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { problemsApi } from '@/api/problems'
import { submissionsApi } from '@/api/submissions'
import type { ProblemDetail, SubmissionResponse } from '@/types/api'
import { useAuthStore } from '@/stores/auth'
import MarkdownIt from 'markdown-it'

const md = new MarkdownIt()
const route = useRoute()
const auth = useAuthStore()
const problem = ref<ProblemDetail | null>(null)
const language = ref('cpp')
const code = ref('')
const submitting = ref(false)
const submission = ref<SubmissionResponse | null>(null)

let editor: any = null
const editorContainer = ref<HTMLElement | null>(null)

const defaultCodes: Record<string, string> = {
  cpp: `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Your code here\n    return 0;\n}`,
  c: `#include <stdio.h>\n\nint main() {\n    // Your code here\n    return 0;\n}`,
}

function renderMarkdown(text: string): string {
  return md.render(text)
}

async function initMonaco() {
  const monaco = await import('monaco-editor')

  // Configure worker using inline blob URL
  const E = window as any
  if (!E.MonacoEnvironment) {
    E.MonacoEnvironment = {
      getWorker(_: string, label: string) {
        const workerCode = `self.MonacoEnvironment = { baseUrl: 'https://cdn.jsdelivr.net/npm/monaco-editor@0.52.0/min/' }; importScripts('https://cdn.jsdelivr.net/npm/monaco-editor@0.52.0/min/vs/base/worker/workerMain.js');`
        const blob = new Blob([workerCode], { type: 'application/javascript' })
        return new Worker(URL.createObjectURL(blob))
      },
    }
  }

  return monaco
}

onMounted(async () => {
  const id = Number(route.params.id)
  const res = await problemsApi.get(id)
  problem.value = res.data
  code.value = defaultCodes[language.value]

  await nextTick()

  if (editorContainer.value) {
    const monaco = await initMonaco()
    editor = monaco.editor.create(editorContainer.value, {
      value: code.value,
      language: language.value === 'c' ? 'c' : 'cpp',
      theme: 'vs-dark',
      minimap: { enabled: false },
      fontSize: 14,
      scrollBeyondLastLine: false,
      automaticLayout: true,
    })
    editor.onDidChangeModelContent(() => {
      code.value = editor.getValue()
    })
  }
})

async function switchLanguage(lang: string) {
  language.value = lang
  if (editor) {
    const monaco = await import('monaco-editor')
    const model = editor.getModel()
    if (model) {
      monaco.editor.setModelLanguage(model, lang === 'c' ? 'c' : 'cpp')
    }
    editor.setValue(defaultCodes[lang])
    code.value = defaultCodes[lang]
  }
}

async function handleSubmit() {
  if (!problem.value || !auth.isAuthenticated) return
  submitting.value = true
  submission.value = null

  try {
    const res = await submissionsApi.create(problem.value.id, language.value, code.value)
    submission.value = res.data
  } catch (e: any) {
    alert(e.response?.data?.detail || '提交失败')
  } finally {
    submitting.value = false
  }
}

function difficultyLabel(d: number) {
  return d === 1 ? '简单' : d === 2 ? '中等' : '困难'
}

function difficultyColor(d: number) {
  return d === 1 ? 'text-green-400' : d === 2 ? 'text-yellow-400' : 'text-red-400'
}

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
</script>

<template>
  <div v-if="problem" class="flex gap-4 h-[calc(100vh-80px)]">
    <!-- Left: Problem description -->
    <div class="w-1/2 overflow-y-auto pr-4">
      <div class="flex items-center gap-3 mb-4">
        <h1 class="text-2xl font-bold">{{ problem.title }}</h1>
        <span :class="difficultyColor(problem.difficulty)" class="font-medium">{{ difficultyLabel(problem.difficulty) }}</span>
      </div>

      <div class="flex gap-2 mb-4">
        <span v-for="tag in problem.tags" :key="tag.id"
          class="bg-gray-700 text-gray-300 text-xs px-2 py-1 rounded">{{ tag.name }}</span>
      </div>

      <div class="text-sm text-gray-400 mb-4">
        时间限制: {{ problem.time_limit_ms }}ms | 内存限制: {{ problem.memory_limit_mb }}MB
      </div>

      <div class="prose prose-invert max-w-none mb-6" v-html="renderMarkdown(problem.description)"></div>

      <div class="mb-4">
        <h3 class="font-bold mb-2">示例输入</h3>
        <pre class="bg-gray-800 p-3 rounded text-sm">{{ problem.sample_input }}</pre>
      </div>
      <div class="mb-4">
        <h3 class="font-bold mb-2">示例输出</h3>
        <pre class="bg-gray-800 p-3 rounded text-sm">{{ problem.sample_output }}</pre>
      </div>

      <div v-if="problem.hint" class="mb-4">
        <h3 class="font-bold mb-2">提示</h3>
        <p class="text-gray-400 text-sm">{{ problem.hint }}</p>
      </div>
    </div>

    <!-- Right: Code editor + submit -->
    <div class="w-1/2 flex flex-col">
      <div class="flex items-center gap-2 mb-2">
        <select v-model="language" @change="switchLanguage(language)"
          class="bg-gray-800 border border-gray-700 rounded px-2 py-1 text-sm text-white">
          <option value="cpp">C++</option>
          <option value="c">C</option>
        </select>
        <button v-if="auth.isAuthenticated" @click="handleSubmit" :disabled="submitting"
          class="bg-green-600 hover:bg-green-700 px-4 py-1 rounded text-sm font-medium disabled:opacity-50">
          {{ submitting ? '判题中...' : '提交' }}
        </button>
        <RouterLink v-else to="/login" class="text-blue-400 text-sm">登录后提交</RouterLink>
      </div>

      <div ref="editorContainer" class="flex-1 border border-gray-700 rounded" style="min-height: 400px;"></div>

      <!-- Submission result -->
      <div v-if="submission" class="mt-4 bg-gray-800 rounded p-4">
        <div class="flex items-center gap-2 mb-2">
          <span class="font-bold">状态:</span>
          <span :class="statusColor(submission.status)" class="font-medium">
            {{ statusLabel(submission.status) }}
          </span>
        </div>
        <div v-if="submission.test_cases_total > 0" class="text-sm text-gray-400 mb-1">
          测试用例: {{ submission.test_cases_passed }} / {{ submission.test_cases_total }}
        </div>
        <div v-if="submission.exec_time_ms !== null" class="text-sm text-gray-400 mb-1">
          耗时: {{ submission.exec_time_ms }}ms
        </div>
        <div v-if="submission.memory_used_kb !== null && submission.memory_used_kb > 0" class="text-sm text-gray-400 mb-1">
          内存: {{ Math.round(submission.memory_used_kb / 1024) }}MB
        </div>
        <div v-if="submission.score > 0" class="text-sm text-gray-400 mb-1">
          得分: {{ submission.score }}
        </div>
        <div v-if="submission.compile_output" class="mt-2">
          <h4 class="font-bold text-sm text-red-400 mb-1">编译输出:</h4>
          <pre class="bg-gray-900 p-2 rounded text-xs text-red-300 overflow-x-auto">{{ submission.compile_output }}</pre>
        </div>
        <div v-if="submission.error_message" class="mt-2">
          <h4 class="font-bold text-sm text-red-400 mb-1">错误信息:</h4>
          <pre class="bg-gray-900 p-2 rounded text-xs text-red-300">{{ submission.error_message }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>
