import client from './client'
import type { PaginatedResponse, SubmissionResponse, SubmissionListItem } from '@/types/api'

export const submissionsApi = {
  create(problem_id: number, language: string, source_code: string) {
    return client.post<SubmissionResponse>('/submissions', {
      problem_id,
      language,
      source_code,
    })
  },
  get(id: string) {
    return client.get<SubmissionResponse>(`/submissions/${id}`)
  },
  list(params: { page?: number; size?: number; problem_id?: number }) {
    return client.get<PaginatedResponse<SubmissionListItem>>('/submissions', { params })
  },
}
