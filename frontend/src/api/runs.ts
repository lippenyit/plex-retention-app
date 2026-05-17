// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Run history and manual trigger API calls.

import type { Run, RunWithItems } from '@/types/api'
import { apiClient } from './client'

export const runsApi = {
  list: (limit?: number) =>
    apiClient.get<Run[]>('/runs', { params: limit ? { limit } : undefined }),

  get: (id: number) =>
    apiClient.get<RunWithItems>(`/runs/${id}`),

  triggerApply: () =>
    apiClient.post<Run>('/runs/apply'),
}
