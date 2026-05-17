// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Dashboard page: overview stats, connection status, quick action buttons.

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import {
  Wifi, WifiOff, Library, Clock,
  Play, Search, AlertCircle, Loader2
} from 'lucide-react'
import { settingsApi } from '@/api/settings'
import { runsApi } from '@/api/runs'
import { formatRelativeDate, formatDate } from '@/lib/utils'

export default function DashboardPage() {
  const queryClient = useQueryClient()
  const navigate = useNavigate()

  const { data: stats, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: () => settingsApi.dashboard().then((r) => r.data),
    refetchInterval: 30_000,
  })

  const applyMutation = useMutation({
    mutationFn: () => runsApi.triggerApply().then((r) => r.data),
    onSuccess: (run) => {
      queryClient.invalidateQueries({ queryKey: ['dashboard'] })
      queryClient.invalidateQueries({ queryKey: ['runs'] })
      navigate(`/runs?run=${run.id}`)
    },
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="animate-spin text-gray-400" size={32} />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-100">Dashboard</h1>
        <button
          onClick={() => applyMutation.mutate()}
          disabled={applyMutation.isPending}
          className="btn-primary"
        >
          {applyMutation.isPending
            ? <Loader2 size={14} className="animate-spin" />
            : <Play size={14} />}
          Apply retention
        </button>
      </div>

      {/* Connection status */}
      <div className="card p-4 flex items-center gap-3">
        {stats?.plex_connected ? (
          <Wifi className="text-green-400" size={20} />
        ) : (
          <WifiOff className="text-red-400" size={20} />
        )}
        <div>
          <p className="text-sm font-medium text-gray-200">
            {stats?.plex_connected ? 'Plex connected' : 'Plex not connected'}
          </p>
          {stats?.plex_server_name && (
            <p className="text-xs text-gray-400">{stats.plex_server_name}</p>
          )}
        </div>
        {!stats?.plex_connected && (
          <a href="/settings" className="ml-auto text-sm text-plex hover:underline">
            Configure →
          </a>
        )}
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          icon={<Library size={18} className="text-blue-400" />}
          label="Active libraries"
          value={String(stats?.active_library_count ?? 0)}
        />
        <StatCard
          icon={<Search size={18} className="text-yellow-400" />}
          label="Candidates (last run)"
          value={String(stats?.dry_run_candidate_count ?? 0)}
        />
        <StatCard
          icon={<Clock size={18} className="text-gray-400" />}
          label="Next run"
          value={stats?.next_run_at ? formatRelativeDate(stats.next_run_at) : 'Not scheduled'}
          sub={stats?.next_run_at ? formatDate(stats.next_run_at) : ''}
        />
      </div>

      {/* Last run info */}
      <div className="card p-5 space-y-1">
        <h2 className="text-sm font-semibold text-gray-300">Last run</h2>
        {stats?.last_run_at ? (
          <p className="text-sm text-gray-400">
            {formatRelativeDate(stats.last_run_at)} — {formatDate(stats.last_run_at)}
          </p>
        ) : (
          <p className="text-sm text-gray-500">No runs yet</p>
        )}
      </div>

      {/* Errors */}
      {stats?.last_errors && stats.last_errors.length > 0 && (
        <div className="card p-5 border-red-900 space-y-2">
          <div className="flex items-center gap-2 text-red-400">
            <AlertCircle size={16} />
            <h2 className="text-sm font-semibold">Recent errors</h2>
          </div>
          <ul className="space-y-1">
            {stats.last_errors.map((err, i) => (
              <li key={i} className="text-sm text-red-300 font-mono">{err}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  )
}

function StatCard({
  icon, label, value, sub
}: {
  icon: React.ReactNode
  label: string
  value: string
  sub?: string
}) {
  return (
    <div className="card p-5 space-y-3">
      <div className="flex items-center gap-2 text-gray-400">
        {icon}
        <span className="text-xs font-medium">{label}</span>
      </div>
      <p className="text-2xl font-bold text-gray-100">{value}</p>
      {sub && <p className="text-xs text-gray-500">{sub}</p>}
    </div>
  )
}
