<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRoute, RouterLink } from 'vue-router'
import { problemsApi } from '@/api/problems'
import { submissionsApi } from '@/api/submissions'
import type { ProblemDetail, SubmissionResponse } from '@/types/api'
import { useAuthStore } from '@/stores/auth'
import MarkdownIt from 'markdown-it'
import * as monaco from 'monaco-editor'

const md = new MarkdownIt()
const route = useRoute()
const auth = useAuthStore()
const problem = ref<ProblemDetail | null>(null)
const language = ref('cpp')
const code = ref('')
const submitting = ref(false)
const submission = ref<SubmissionResponse | null>(null)
const pollingTimer = ref<number | null>(null)

let editor: monaco.editor.IStandaloneCodeEditor | null = null
const editorContainer = ref<HTMLElement | null>(null)

const defaultCode = computed(() => {
  if (language.value === 'c') {
    return `#include <stdio.h>\n\nint main() {\n    // Your code here\n    return 0;\n}`
  }
  return `#include <iostream>\nusing namespace std;\n\nint main() {\n    // Your code here\n    return 0;\n}`
})

function renderMarkdown(text: string): string {
  return md.render(text)
}

onMounted(async () => {
  const id = Number(route.params.id)
  const res = await problemsApi.get(id)
  problem.value = res.data
  code.value = defaultCode.value

  if (editorContainer.value) {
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
      code.value = editor!.getValue()
    })
  }
})

onUnmounted(() => {
  editor?.dispose()
  if (pollingTimer.value) clearInterval(pollingTimer.value)
})

function switchLanguage(lang: string) {
  language.value = lang
  if (editor) {
    const model = editor.getModel()
    if (model) {
      monaco.editor.setModelLanguage(model, lang === 'c' ? 'c' : 'cpp')
    }
    editor.setValue(defaultCode.value)
  }
}

async function handleSubmit() {
  if (!problem.value || !auth.isAuthenticated) return
  submitting.value = true
  submission.value = null

  try {
    const res = await submissionsApi.create(problem.value.id, language.value, code.value)
    submission.value = res.data
    startPolling(res.data.id)
  } catch (e: any) {
    alert(e.response?.data?.detail || 'Submit failed')
  } finally {
    submitting.value = false
  }
}

function startPolling(submissionId: string) {
  if (pollingTimer.value) clearInterval(pollingTimer.value)
  pollingTimer.value = window.setInterval(async () => {
    try {
      const res = await submissionsApi.get(submissionId)
      submission.value = res.data
      const s = res.data.status
      if (s !== 'pending' && s !== 'compiling' && s !== 'running') {
        if (pollingTimer.value) clearInterval(pollingTimer.value)
      }
    } catch {
      // ignore
    }
  }, 2000)
}

function difficultyLabel(d: number) {
  return d === 1 ? 'Easy' : d === 2 ? 'Medium' : 'Hard'
}

function difficultyColor(d: number) {
  return d === 1 ? 'text-green-400' : d === 2 ? 'text-yellow-400' : 'text-red-400'
}

function statusColor(s: string) {
  if (s === 'accepted') return 'text-green-400'
  if (s === 'pending' || s === 'compiling' || s === 'running') return 'text-yellow-400'
  return 'text-red-400'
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
        Time Limit: {{ problem.time_limit_ms }}ms | Memory Limit: {{ problem.memory_limit_mb }}MB
      </div>

      <div class="prose prose-invert max-w-none mb-6" v-html="renderMarkdown(problem.description)"></div>

      <div class="mb-4">
        <h3 class="font-bold mb-2">Sample Input</h3>
        <pre class="bg-gray-800 p-3 rounded text-sm">{{ problem.sample_input }}</pre>
      </div>
      <div class="mb-4">
        <h3 class="font-bold mb-2">Sample Output</h3>
        <pre class="bg-gray-800 p-3 rounded text-sm">{{ problem.sample_output }}</pre>
      </div>

      <div v-if="problem.hint" class="mb-4">
        <h3 class="font-bold mb-2">Hint</h3>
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
          {{ submitting ? 'Submitting...' : 'Submit' }}
        </button>
        <RouterLink v-else to="/login" class="text-blue-400 text-sm">Login to submit</RouterLink>
      </div>

      <div ref="editorContainer" class="flex-1 border border-gray-700 rounded min-h-[400px]"></div>

      <!-- Submission result -->
      <div v-if="submission" class="mt-4 bg-gray-800 rounded p-4">
        <div class="flex items-center gap-2 mb-2">
          <span class="font-bold">Status:</span>
          <span :class="statusColor(submission.status)" class="font-medium capitalize">
            {{ submission.status.replace(/_/g, ' ') }}
          </span>
        </div>
        <div v-if="submission.test_cases_total > 0" class="text-sm text-gray-400 mb-1">
          Test Cases: {{ submission.test_cases_passed }} / {{ submission.test_cases_total }}
        </div>
        <div v-if="submission.exec_time_ms !== null" class="text-sm text-gray-400 mb-1">
          Time: {{ submission.exec_time_ms }}ms
        </div>
        <div v-if="submission.memory_used_kb !== null" class="text-sm text-gray-400 mb-1">
          Memory: {{ Math.round(submission.memory_used_kb / 1024) }}MB
        </div>
        <div v-if="submission.score > 0" class="text-sm text-gray-400 mb-1">
          Score: {{ submission.score }}
        </div>
        <div v-if="submission.compile_output" class="mt-2">
          <h4 class="font-bold text-sm text-red-400 mb-1">Compile Output:</h4>
          <pre class="bg-gray-900 p-2 rounded text-xs text-red-300 overflow-x-auto">{{ submission.compile_output }}</pre>
        </div>
        <div v-if="submission.error_message" class="mt-2">
          <h4 class="font-bold text-sm text-red-400 mb-1">Error:</h4>
          <pre class="bg-gray-900 p-2 rounded text-xs text-red-300">{{ submission.error_message }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>
