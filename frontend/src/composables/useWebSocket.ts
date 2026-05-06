import { ref, onUnmounted } from 'vue'

export function useWebSocket(url: string, token: string) {
  const data = ref<any>(null)
  const connected = ref(false)
  let ws: WebSocket | null = null
  let pollTimer: number | null = null

  function connect() {
    const wsUrl = `${url}?token=${token}`
    ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      connected.value = true
    }

    ws.onmessage = (event) => {
      data.value = JSON.parse(event.data)
    }

    ws.onclose = () => {
      connected.value = false
    }

    ws.onerror = () => {
      connected.value = false
      // Fallback to polling will be handled by the caller
    }
  }

  function disconnect() {
    if (ws) {
      ws.close()
      ws = null
    }
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  onUnmounted(disconnect)

  return { data, connected, connect, disconnect }
}
