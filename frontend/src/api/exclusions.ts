// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Exclusion management API calls.

import type { Exclusion } from '@/types/api'
import { apiClient } from './client'

export const exclusionsApi = {
  list: () =>
    apiClient.get<Exclusion[]>('/exclusions'),

  upsert: (data: {
    plex_item_id: string
    plex_library_id: string
    title: string
    exclusion_type: string
    note?: string
  }) => apiClient.post<Exclusion>('/exclusions', data),

  delete: (plex_item_id: string) =>
    apiClient.delete(`/exclusions/${plex_item_id}`),
}
