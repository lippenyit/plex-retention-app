// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Candidates page: shows what the retention engine would delete and why.
// Triggered from the most recent dry-run result.
// Allows marking individual items as excluded.

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Loader2, Shield, Trash2, Eye, SkipForward } from 'lucide-react'
import { runsApi } from '@/api/runs'
import { exclusionsApi } from '@/api/exclusions'
import type { RunItem } from '@/types/api'
import { formatBytes, formatDateShort, formatRelativeDate } from '@/lib/utils'

export default function CandidatesPage() {
  const queryClient = useQueryClient()

  const { data: runs } = useQuery({
    queryKey: ['runs'],
    queryFn: () => runsApi.list(1).then((r) => r.data),
  })

  const latestRun = runs?.[0]

  const { data: runDetail, isLoading } = useQuery({
    queryKey: ['run', latestRun?.id],
    queryFn: () => runsApi.get(latestRun!.id).then((r) => r.data),
    enabled: !!latestRun,
  })

  const excludeMutation = useMutation({
    mutationFn: (params: { item: RunItem; type: string }) =>
      exclusionsApi.upsert({
        plex_item_id: params.item.plex_item_id,
        plex_library_id: params.item.plex_library_id,
        title: params.item.title,
        exclusion_type: params.type,
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['exclusions'] }),
  })

  const items = runDetail?.items ?? []
  const candidates = items.filter((i) => i.reason?.startsWith('[dry-run]') || i.decision === 'quarantined' || i.decision === 'deleted')
  const skipped = items.filter((i) => !candidates.includes(i))

  if (!latestRun) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold text-gray-100">Candidates</h1>
        <div className="card p-8 text-center text-gray-400">
          <p>No runs yet. Use "Dry-run now" on the dashboard to see what would be deleted.</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-100">Candidates</h1>
          <p className="text-sm text-gray-400 mt-1">
            From run #{latestRun.id} — {formatRelativeDate(latestRun.started_at)}
            {latestRun.is_dry_run && (
              <span className="ml-2 badge-yellow">Dry-run</span>
            )}
          </p>
        </div>
      </div>

      {isLoading && (
        <div className="flex justify-center h-32 items-center">
          <Loader2 className="animate-spin text-gray-400" size={24} />
        </div>
      )}

      {/* Candidate items */}
      {candidates.length > 0 && (
        <div className="space-y-3">
          <h2 className="text-sm font-semibold text-gray-300">
            Deletion candidates ({candidates.length})
          </h2>
          {candidates.map((item) => (
            <CandidateRow
              key={item.id}
              item={item}
              onExclude={(type) => excludeMutation.mutate({ item, type })}
            />
          ))}
        </div>
      )}

      {/* Skipped items */}
      {skipped.length > 0 && (
        <details className="space-y-3">
          <summary className="text-sm font-semibold text-gray-400 cursor-pointer hover:text-gray-300">
            Skipped / protected ({skipped.length})
          </summary>
          <div className="mt-3 space-y-2">
            {skipped.map((item) => (
              <div key={item.id} className="card p-3 flex items-center gap-3 opacity-60">
                <SkipForward size={14} className="text-gray-500 flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <span className="text-sm text-gray-300 truncate">{item.title}</span>
                  {item.year && <span className="text-xs text-gray-500 ml-1">({item.year})</span>}
                </div>
                <span className="text-xs text-gray-500 flex-shrink-0">{item.reason}</span>
              </div>
            ))}
          </div>
        </details>
      )}

      {items.length === 0 && !isLoading && (
        <div className="card p-8 text-center text-gray-400">
          No items in this run.
        </div>
      )}
    </div>
  )
}

function CandidateRow({
  item, onExclude
}: {
  item: RunItem
  onExclude: (type: string) => void
}) {
  const decisionColor = {
    quarantined: 'badge-blue',
    deleted: 'badge-red',
    skipped: 'badge-gray',
    error: 'badge-red',
  }[item.decision] ?? 'badge-gray'

  return (
    <div className="card p-4 space-y-3">
      <div className="flex items-start gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-medium text-gray-100">{item.title}</span>
            {item.year && <span className="text-xs text-gray-500">({item.year})</span>}
            <span className={decisionColor}>{item.decision}</span>
            {item.on_watchlist && <span className="badge-yellow">Watchlist</span>}
          </div>
          <p className="text-xs text-gray-400 mt-1 font-mono truncate">
            {item.file_path}
          </p>
        </div>
        <div className="flex-shrink-0 text-right">
          <p className="text-sm font-medium text-gray-300">{formatBytes(item.file_size_bytes)}</p>
        </div>
      </div>

      {/* Dates */}
      <div className="grid grid-cols-3 gap-4 text-xs text-gray-500">
        <div>
          <span className="text-gray-600">Added</span>
          <p className="text-gray-400">{formatDateShort(item.added_at)}</p>
        </div>
        <div>
          <span className="text-gray-600">Watched</span>
          <p className="text-gray-400">{formatDateShort(item.viewed_at)}</p>
        </div>
        <div>
          <span className="text-gray-600">Expires</span>
          <p className="text-gray-400">{formatDateShort(item.retention_expires_at)}</p>
        </div>
      </div>

      <p className="text-xs text-gray-500 italic">{item.reason}</p>

      {/* Quick exclusion actions */}
      <div className="flex gap-2 flex-wrap">
        <button
          onClick={() => onExclude('never_delete')}
          className="btn-secondary text-xs py-1 px-2"
        >
          <Shield size={12} /> Never delete
        </button>
        <button
          onClick={() => onExclude('ignore_once')}
          className="btn-secondary text-xs py-1 px-2"
        >
          <Eye size={12} /> Ignore once
        </button>
        <button
          onClick={() => onExclude('delete_next')}
          className="btn-danger text-xs py-1 px-2"
        >
          <Trash2 size={12} /> Delete next scan
        </button>
      </div>
    </div>
  )
}
