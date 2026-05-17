// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Libraries page: shows Plex libraries and their per-library retention settings.
// Admins can enable/disable retention and configure per-library settings here.

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Loader2, CheckCircle, XCircle, Settings2 } from 'lucide-react'
import { librariesApi } from '@/api/libraries'
import type { Library, PlexLibraryInfo } from '@/types/api'
import { cn } from '@/lib/utils'

export default function LibrariesPage() {
  const queryClient = useQueryClient()
  const [editId, setEditId] = useState<number | null>(null)

  const { data: plexLibs, isLoading: loadingPlex } = useQuery({
    queryKey: ['plex-libraries'],
    queryFn: () => librariesApi.listPlex().then((r) => r.data),
  })

  const { data: localLibs } = useQuery({
    queryKey: ['libraries'],
    queryFn: () => librariesApi.list().then((r) => r.data),
  })

  const createMutation = useMutation({
    mutationFn: (plib: PlexLibraryInfo) =>
      librariesApi.create({
        plex_library_id: plib.plex_library_id,
        plex_library_name: plib.name,
        plex_library_type: plib.type,
      }).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['libraries'] })
      queryClient.invalidateQueries({ queryKey: ['plex-libraries'] })
    },
  })

  const localById = new Map(localLibs?.map((l) => [l.plex_library_id, l]) ?? [])

  if (loadingPlex) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="animate-spin text-gray-400" size={32} />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-100">Libraries</h1>

      {plexLibs?.length === 0 && (
        <div className="card p-8 text-center text-gray-400">
          <p>No Plex libraries found. Check your Plex connection in Settings.</p>
        </div>
      )}

      <div className="space-y-3">
        {plexLibs?.map((plib) => {
          const local = localById.get(plib.plex_library_id)
          return (
            <LibraryRow
              key={plib.plex_library_id}
              plib={plib}
              local={local}
              onConfigure={() => {
                if (!local) {
                  createMutation.mutate(plib)
                } else {
                  setEditId(local.id)
                }
              }}
              editing={editId === local?.id}
              onClose={() => setEditId(null)}
            />
          )
        })}
      </div>
    </div>
  )
}

function LibraryRow({
  plib, local, onConfigure, editing, onClose
}: {
  plib: PlexLibraryInfo
  local: Library | undefined
  onConfigure: () => void
  editing: boolean
  onClose: () => void
}) {
  const queryClient = useQueryClient()

  const updateMutation = useMutation({
    mutationFn: (data: Partial<Library>) =>
      librariesApi.update(local!.id, data).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['libraries'] })
      queryClient.invalidateQueries({ queryKey: ['plex-libraries'] })
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      onClose()
    },
    onError: () => {},
  })

  return (
    <div className="card overflow-hidden">
      <div className="p-4 flex items-center gap-4">
        <div className="flex-shrink-0">
          {local?.retention_enabled ? (
            <CheckCircle size={18} className="text-green-400" />
          ) : (
            <XCircle size={18} className="text-gray-600" />
          )}
        </div>

        <div className="flex-1 min-w-0">
          <p className="font-medium text-gray-100 truncate">{plib.name}</p>
          <p className="text-xs text-gray-400">
            {plib.type} · {plib.item_count} items · ID: {plib.plex_library_id}
          </p>
        </div>

        <div className="flex items-center gap-2 flex-shrink-0">
          {local ? (
            <>
              {local.retention_enabled
                ? <span className="badge-green">Active</span>
                : <span className="badge-gray">Disabled</span>}
              {local.dry_run && <span className="badge-yellow">Dry-run</span>}
              <span className="text-xs text-gray-500">{local.retention_days}d</span>
            </>
          ) : (
            <span className="badge-gray">Not configured</span>
          )}
        </div>

        <button onClick={onConfigure} className="btn-secondary flex-shrink-0">
          <Settings2 size={14} />
          {local ? 'Configure' : 'Add'}
        </button>
      </div>

      {editing && local && (
        <LibraryEditor
          library={local}
          onSave={(data) => updateMutation.mutate(data)}
          onCancel={onClose}
          saving={updateMutation.isPending}
          saveError={updateMutation.isError}
        />
      )}
    </div>
  )
}

const SCHEDULE_PRESETS = [
  { label: 'Every 6 hours',       value: '0 */6 * * *' },
  { label: 'Every 12 hours',      value: '0 */12 * * *' },
  { label: 'Daily (3:00 AM)',      value: '0 3 * * *' },
  { label: 'Weekly (Monday 3 AM)', value: '0 3 * * 1' },
  { label: 'Custom',               value: '__custom__' },
]

function LibraryEditor({
  library, onSave, onCancel, saving, saveError
}: {
  library: Library
  onSave: (data: Partial<Library>) => void
  onCancel: () => void
  saving: boolean
  saveError?: boolean
}) {
  const isPreset = SCHEDULE_PRESETS.slice(0, -1).some(o => o.value === library.schedule_cron)

  const [form, setForm] = useState({
    retention_enabled: library.retention_enabled,
    retention_days: library.retention_days,
    min_age_days: library.min_age_days,
    dry_run: library.dry_run,
    watchlist_protection: library.watchlist_protection,
    schedule_cron: library.schedule_cron,
    plex_scan_mode: library.plex_scan_mode,
    // If library already has a custom cron, start in custom mode with that value
    _custom_cron: isPreset ? '' : library.schedule_cron,
    _is_custom: !isPreset,
  })

  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})

  const effectiveCron = form._is_custom ? form._custom_cron : form.schedule_cron
  const canSave = !form._is_custom || form._custom_cron.trim() !== ''

  const handleSave = () => {
    const errs: Record<string, string> = {}
    if (!Number.isInteger(form.retention_days) || form.retention_days < 0)
      errs.retention_days = 'Must be 0 or more'
    if (!Number.isInteger(form.min_age_days) || form.min_age_days < 0)
      errs.min_age_days = 'Cannot be negative'
    if (form._is_custom && !form._custom_cron.trim())
      errs.schedule_cron = 'Enter a cron expression'
    setFieldErrors(errs)
    if (Object.keys(errs).length > 0) return
    onSave({
      retention_enabled: form.retention_enabled,
      retention_days: form.retention_days,
      min_age_days: form.min_age_days,
      dry_run: form.dry_run,
      watchlist_protection: form.watchlist_protection,
      schedule_cron: effectiveCron,
      plex_scan_mode: form.plex_scan_mode,
    })
  }

  return (
    <div className="border-t border-gray-800 p-5 bg-gray-900/50 space-y-5">
      {/* Row 1: Retention (left) | Safety + Plex scan (right) */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Retention */}
        <div className="space-y-3">
          <h3 className="text-sm font-semibold text-gray-300">Retention</h3>
          <Toggle
            label="Enable retention"
            checked={form.retention_enabled}
            onChange={(v) => setForm({ ...form, retention_enabled: v })}
          />
          <div>
            <label className="text-xs text-gray-400">Retention days after watched</label>
            <input
              type="number"
              min={0}
              className={cn('input mt-1', fieldErrors.retention_days && 'border-red-500')}
              value={form.retention_days}
              onChange={(e) => setForm({ ...form, retention_days: Number(e.target.value) })}
            />
            {fieldErrors.retention_days && (
              <p className="text-xs text-red-400 mt-1">{fieldErrors.retention_days}</p>
            )}
          </div>
          <div>
            <label className="text-xs text-gray-400">Minimum age since added (days)</label>
            <input
              type="number"
              min={0}
              className={cn('input mt-1', fieldErrors.min_age_days && 'border-red-500')}
              value={form.min_age_days}
              onChange={(e) => setForm({ ...form, min_age_days: Number(e.target.value) })}
            />
            {fieldErrors.min_age_days && (
              <p className="text-xs text-red-400 mt-1">{fieldErrors.min_age_days}</p>
            )}
          </div>
        </div>

        {/* Safety + Plex scan */}
        <div className="space-y-5">
          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-gray-300">Safety</h3>
            <Toggle
              label="Dry-run mode (no actual changes)"
              checked={form.dry_run}
              onChange={(v) => setForm({ ...form, dry_run: v })}
            />
            <Toggle
              label="Watchlist protection"
              checked={form.watchlist_protection}
              onChange={(v) => setForm({ ...form, watchlist_protection: v })}
            />
          </div>

          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-gray-300">Plex scan after delete</h3>
            <select
              className="input"
              value={form.plex_scan_mode}
              onChange={(e) => setForm({ ...form, plex_scan_mode: e.target.value })}
            >
              <option value="none">Do nothing</option>
              <option value="scan">Library scan</option>
              <option value="scan_and_empty_trash">Library scan + empty trash</option>
            </select>
          </div>
        </div>
      </div>

      {/* Row 2: Schedule (full width) */}
      <div className="space-y-3 pt-1">
        <h3 className="text-sm font-semibold text-gray-300">Schedule</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div>
            <label className="text-xs text-gray-400">Run frequency</label>
            <select
              className="input mt-1"
              value={form._is_custom ? '__custom__' : form.schedule_cron}
              onChange={(e) => {
                if (e.target.value === '__custom__') {
                  setForm({ ...form, _is_custom: true, _custom_cron: '' })
                } else {
                  setForm({ ...form, _is_custom: false, schedule_cron: e.target.value })
                }
              }}
            >
              {SCHEDULE_PRESETS.map((o) => (
                <option key={o.value} value={o.value}>{o.label}</option>
              ))}
            </select>
          </div>
          {form._is_custom && (
            <div>
              <label className="text-xs text-gray-400">Custom cron expression</label>
              <input
                type="text"
                className="input mt-1 font-mono"
                value={form._custom_cron}
                onChange={(e) => setForm({ ...form, _custom_cron: e.target.value })}
                placeholder="0 3 * * *"
              />
            </div>
          )}
        </div>
      </div>

      {/* Actions */}
      <div className="flex items-center gap-3 pt-2 border-t border-gray-800">
        <button
          onClick={handleSave}
          disabled={saving || !canSave}
          className="btn-primary"
        >
          {saving ? <Loader2 size={14} className="animate-spin" /> : null}
          Save
        </button>
        <button onClick={onCancel} className="btn-secondary">
          Cancel
        </button>
        {saveError && (
          <p className="text-xs text-red-400 ml-2">Save failed. Please try again.</p>
        )}
      </div>
    </div>
  )
}

function Toggle({
  label, checked, onChange, danger = false
}: {
  label: string
  checked: boolean
  onChange: (v: boolean) => void
  danger?: boolean
}) {
  return (
    <label className="flex items-center gap-3 cursor-pointer">
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(!checked)}
        className={cn(
          'relative inline-flex h-5 w-9 items-center rounded-full transition-colors flex-shrink-0',
          checked
            ? danger ? 'bg-red-600' : 'bg-plex'
            : 'bg-gray-700'
        )}
      >
        <span
          className={cn(
            'inline-block h-3.5 w-3.5 transform rounded-full bg-white transition-transform',
            checked ? 'translate-x-5' : 'translate-x-0.5'
          )}
        />
      </button>
      <span className={cn('text-sm', danger ? 'text-red-300' : 'text-gray-300')}>
        {label}
      </span>
    </label>
  )
}
