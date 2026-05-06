import client from './client'
import type { PaginatedResponse, ProblemListItem, ProblemDetail } from '@/types/api'

export const problemsApi = {
  list(params: {
    page?: number
    size?: number
    difficulty?: number
    tag?: string
    q?: string
  }) {
    return client.get<PaginatedResponse<ProblemListItem>>('/problems', { params })
  },
  get(id: number) {
    return client.get<ProblemDetail>(`/problems/${id}`)
  },
}
