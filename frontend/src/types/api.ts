// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Shared TypeScript types mirroring the backend Pydantic schemas.
// Keep these in sync with backend/app/schemas/*.py.

export interface Library {
  id: number
  plex_library_id: string
  plex_library_name: string
  plex_library_type: string
  retention_enabled: boolean
  retention_days: number
  min_age_days: number
  dry_run: boolean
  watchlist_protection: boolean
  schedule_cron: string
  watched_user_mode: string
  watched_user_ids: string | null
  plex_scan_mode: string
  created_at: string
  updated_at: string
}

export type LibraryUpdate = Omit<Library,
  'id' | 'plex_library_id' | 'plex_library_name' | 'plex_library_type' | 'created_at' | 'updated_at'
>

export interface PlexLibraryInfo {
  plex_library_id: string
  name: string
  type: string
  agent: string
  item_count: number
  configured: boolean
  retention_enabled: boolean
}

export interface RunItem {
  id: number
  run_id: number
  plex_item_id: string
  plex_library_id: string
  title: string
  year: number | null
  file_path: string | null
  file_size_bytes: number
  added_at: string | null
  viewed_at: string | null
  retention_expires_at: string | null
  on_watchlist: boolean
  decision: 'quarantined' | 'deleted' | 'skipped' | 'error'
  reason: string | null
}

export interface Run {
  id: number
  trigger: string
  is_dry_run: boolean
  status: 'running' | 'completed' | 'failed'
  started_at: string
  finished_at: string | null
  scanned_count: number
  candidate_count: number
  actioned_count: number
  skipped_count: number
  error_count: number
  bytes_freed: number
  error_message: string | null
}

export interface RunWithItems extends Run {
  items: RunItem[]
}

export interface QuarantineItem {
  id: number
  plex_item_id: string
  plex_library_id: string
  title: string
  year: number | null
  original_path: string
  quarantine_path: string
  file_size_bytes: number
  quarantined_at: string
  expires_at: string
  permanently_deleted: boolean
  deleted_at: string | null
  restored: boolean
  restored_at: string | null
}

export interface QuarantineSummary {
  active_count: number
  total_size_bytes: number
  next_expiry: string | null
}

export interface Exclusion {
  id: number
  plex_item_id: string
  plex_library_id: string
  title: string
  exclusion_type: 'never_delete' | 'ignore_once' | 'delete_next'
  note: string | null
  created_at: string
  updated_at: string
}

export interface DashboardStats {
  plex_connected: boolean
  plex_server_name: string | null
  active_library_count: number
  last_run_at: string | null
  next_run_at: string | null
  dry_run_candidate_count: number
  last_errors: string[]
}

export interface PlexConnectionSettings {
  plex_url: string
  plex_token: string
}

export interface PlexConnectionTestResult {
  ok: boolean
  server_name: string | null
  error: string | null
}

export interface ApiError {
  error: {
    code: string
    message: string
  }
}
