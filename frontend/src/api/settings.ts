// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Application settings and dashboard API calls.

import type { DashboardStats, PlexConnectionSettings, PlexConnectionTestResult } from '@/types/api'
import { apiClient } from './client'

export const settingsApi = {
  dashboard: () =>
    apiClient.get<DashboardStats>('/settings/dashboard'),

  getPlexSettings: () =>
    apiClient.get<PlexConnectionSettings>('/settings/plex'),

  testPlex: (data: PlexConnectionSettings) =>
    apiClient.post<PlexConnectionTestResult>('/settings/plex/test', data),

  savePlex: (data: PlexConnectionSettings) =>
    apiClient.post<PlexConnectionTestResult>('/settings/plex', data),
}
