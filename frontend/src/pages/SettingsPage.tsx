// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Settings page: Plex connection configuration and exclusions list.

import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { CheckCircle, XCircle, Loader2, Trash2 } from 'lucide-react'
import { settingsApi } from '@/api/settings'
import { exclusionsApi } from '@/api/exclusions'
import type { Exclusion } from '@/types/api'
import { formatDate } from '@/lib/utils'

export default function SettingsPage() {
  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold text-gray-100">Settings</h1>
      <PlexConnectionSettings />
      <ExclusionsList />
    </div>
  )
}

function PlexConnectionSettings() {
  const [url, setUrl] = useState('')
  const [token, setToken] = useState('')
  const [testResult, setTestResult] = useState<{ ok: boolean; name?: string | null; error?: string | null } | null>(null)

  const { data: current } = useQuery({
    queryKey: ['plex-settings'],
    queryFn: () => settingsApi.getPlexSettings().then((r) => r.data),
  })

  const testMutation = useMutation({
    mutationFn: () =>
      settingsApi.testPlex({ plex_url: url, plex_token: token }).then((r) => r.data),
    onSuccess: (data) => setTestResult({ ok: data.ok, name: data.server_name, error: data.error }),
  })

  const saveMutation = useMutation({
    mutationFn: () =>
      settingsApi.savePlex({ plex_url: url, plex_token: token }).then((r) => r.data),
    onSuccess: (data) => setTestResult({ ok: data.ok, name: data.server_name, error: data.error }),
  })

  return (
    <section className="card p-6 space-y-5">
      <h2 className="text-lg font-semibold text-gray-200">Plex Connection</h2>

      {current && (
        <div className="text-sm text-gray-400 space-y-1">
          <p>Current URL: <span className="text-gray-300 font-mono">{current.plex_url || '—'}</span></p>
          <p>Token: <span className="text-gray-300 font-mono">{current.plex_token || '—'}</span></p>
        </div>
      )}

      <div className="space-y-3 max-w-md">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Plex Server URL</label>
          <input
            type="url"
            className="input"
            placeholder="http://192.168.1.x:32400"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
          />
        </div>
        <div>
          <label className="block text-sm text-gray-400 mb-1">Plex Token</label>
          <input
            type="password"
            className="input"
            placeholder="Your Plex token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
          />
          <p className="text-xs text-gray-500 mt-1">
            Find your token in Plex Settings → Troubleshooting → Show advanced → click "Get Online Token"
            or from a media request URL.
          </p>
        </div>
      </div>

      {testResult && (
        <div className={`flex items-center gap-2 text-sm ${testResult.ok ? 'text-green-400' : 'text-red-400'}`}>
          {testResult.ok
            ? <CheckCircle size={16} />
            : <XCircle size={16} />}
          {testResult.ok
            ? `Connected to: ${testResult.name}`
            : `Connection failed: ${testResult.error}`}
        </div>
      )}

      <div className="flex gap-3">
        <button
          onClick={() => testMutation.mutate()}
          disabled={!url || !token || testMutation.isPending}
          className="btn-secondary"
        >
          {testMutation.isPending ? <Loader2 size={14} className="animate-spin" /> : null}
          Test connection
        </button>
        <button
          onClick={() => saveMutation.mutate()}
          disabled={!url || !token || saveMutation.isPending}
          className="btn-primary"
        >
          {saveMutation.isPending ? <Loader2 size={14} className="animate-spin" /> : null}
          Save
        </button>
      </div>
    </section>
  )
}

function ExclusionsList() {
  const queryClient = useQueryClient()

  const { data: exclusions, isLoading } = useQuery({
    queryKey: ['exclusions'],
    queryFn: () => exclusionsApi.list().then((r) => r.data),
  })

  const deleteMutation = useMutation({
    mutationFn: (plex_item_id: string) => exclusionsApi.delete(plex_item_id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['exclusions'] }),
  })

  const typeLabel: Record<Exclusion['exclusion_type'], string> = {
    never_delete: 'Never delete',
    ignore_once: 'Ignore once',
    delete_next: 'Delete next scan',
  }

  const typeBadge: Record<Exclusion['exclusion_type'], string> = {
    never_delete: 'badge-green',
    ignore_once: 'badge-yellow',
    delete_next: 'badge-red',
  }

  return (
    <section className="card p-6 space-y-4">
      <h2 className="text-lg font-semibold text-gray-200">Manual Exclusions</h2>
      <p className="text-sm text-gray-400">
        Per-movie overrides set from the Candidates page.
      </p>

      {isLoading && <Loader2 className="animate-spin text-gray-400" size={20} />}

      {!isLoading && (!exclusions || exclusions.length === 0) && (
        <p className="text-sm text-gray-500">No exclusions set.</p>
      )}

      {exclusions && exclusions.length > 0 && (
        <table className="w-full text-sm">
          <thead className="border-b border-gray-800">
            <tr>
              <th className="text-left py-2 text-xs font-semibold text-gray-400">Movie</th>
              <th className="text-left py-2 text-xs font-semibold text-gray-400">Type</th>
              <th className="text-left py-2 text-xs font-semibold text-gray-400">Set on</th>
              <th className="py-2" />
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800/50">
            {exclusions.map((exc) => (
              <tr key={exc.id}>
                <td className="py-2 text-gray-300">{exc.title}</td>
                <td className="py-2">
                  <span className={typeBadge[exc.exclusion_type]}>
                    {typeLabel[exc.exclusion_type]}
                  </span>
                </td>
                <td className="py-2 text-gray-500 text-xs">{formatDate(exc.created_at)}</td>
                <td className="py-2">
                  <button
                    onClick={() => deleteMutation.mutate(exc.plex_item_id)}
                    className="text-gray-500 hover:text-red-400 transition-colors"
                  >
                    <Trash2 size={14} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}
