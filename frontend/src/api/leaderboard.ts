import client from './client'
import type { LeaderboardEntry } from '@/types/api'

export const leaderboardApi = {
  list(params: { page?: number; size?: number }) {
    return client.get<LeaderboardEntry[]>('/leaderboard', { params })
  },
  getMyRank() {
    return client.get<{ rank: number; solved_count: number }>('/leaderboard/rank/me')
  },
}
