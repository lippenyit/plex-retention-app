// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Library management API calls.

import type { Library, LibraryUpdate, PlexLibraryInfo } from '@/types/api'
import { apiClient } from './client'

export const librariesApi = {
  listPlex: () =>
    apiClient.get<PlexLibraryInfo[]>('/libraries/plex'),

  list: () =>
    apiClient.get<Library[]>('/libraries'),

  get: (id: number) =>
    apiClient.get<Library>(`/libraries/${id}`),

  create: (data: { plex_library_id: string; plex_library_name: string; plex_library_type: string }) =>
    apiClient.post<Library>('/libraries', data),

  update: (id: number, data: Partial<LibraryUpdate>) =>
    apiClient.patch<Library>(`/libraries/${id}`, data),

  delete: (id: number) =>
    apiClient.delete(`/libraries/${id}`),
}
