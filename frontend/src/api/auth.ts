import client from './client'
import type { TokenResponse, UserResponse } from '@/types/api'

export const authApi = {
  register(username: string, email: string, password: string) {
    return client.post<UserResponse>('/auth/register', { username, email, password })
  },
  login(username: string, password: string) {
    return client.post<TokenResponse>('/auth/login', { username, password })
  },
  refresh(refresh_token: string) {
    return client.post<TokenResponse>('/auth/refresh', { refresh_token })
  },
  getMe() {
    return client.get<UserResponse>('/auth/me')
  },
  updateMe(data: { avatar_url?: string; bio?: string }) {
    return client.put<UserResponse>('/auth/me', data)
  },
}
