// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Auth API calls.

import { apiClient } from './client'

export const authApi = {
  login: (password: string) =>
    apiClient.post<{ ok: boolean }>('/auth/login', { password }),

  logout: () => apiClient.post('/auth/logout'),

  me: () => apiClient.get<{ authenticated: boolean }>('/auth/me'),
}
