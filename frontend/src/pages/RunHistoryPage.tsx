// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Run History page: lists all past retention runs with expandable detail view.

import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { ChevronDown, ChevronRight, Loader2, CheckCircle, XCircle, Clock } from 'lucide-react'
import { runsApi } from '@/api/runs'
import type { Run } from '@/types/api'
import { formatBytes, formatDate, formatRelativeDate } from '@/lib/utils'
import { cn } from '@/lib/utils'

export default function RunHistoryPage() {
  const [searchParams] = useSearchParams()
  const autoRunId = searchParams.get('run') ? Number(searchParams.get('run')) : null
  const [expandedId, setExpandedId] = useState<number | null>(autoRunId)

  const { data: runs, isLoading } = useQuery({
    queryKey: ['runs'],
    queryFn: () => runsApi.list(50).then((r) => r.data),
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
      <h1 className="text-2xl font-bold text-gray-100">Run History</h1>

      {(!runs || runs.length === 0) && (
        <div className="card p-8 text-center text-gray-400">
          No runs yet. Trigger a dry-run or wait for the scheduled run.
        </div>
      )}

      <div className="space-y-2">
        {runs?.map((run) => (
          <RunRow
            key={run.id}
            run={run}
            expanded={expandedId === run.id}
            onToggle={() => setExpandedId(expandedId === run.id ? null : run.id)}
          />
        ))}
      </div>
    </div>
  )
}

function RunRow({ run, expanded, onToggle }: { run: Run; expanded: boolean; onToggle: () => void }) {
  const { data: detail } = useQuery({
    queryKey: ['run', run.id],
    queryFn: () => runsApi.get(run.id).then((r) => r.data),
    enabled: expanded,
  })

  const StatusIcon = {
    running: Clock,
    completed: CheckCircle,
    failed: XCircle,
  }[run.status]

  const statusColor = {
    running: 'text-blue-400',
    completed: 'text-green-400',
    failed: 'text-red-400',
  }[run.status]

  return (
    <div className="card overflow-hidden">
      <button
        onClick={onToggle}
        className="w-full p-4 flex items-center gap-4 text-left hover:bg-gray-800/30 transition-colors"
      >
        <StatusIcon size={16} className={cn(statusColor, 'flex-shrink-0')} />
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-medium text-gray-200">Run #{run.id}</span>
            <span className="badge-gray text-xs">{run.trigger}</span>
            {run.is_dry_run && <span className="badge-yellow">dry-run</span>}
          </div>
          <p className="text-xs text-gray-400 mt-0.5">{formatRelativeDate(run.started_at)}</p>
        </div>
        <div className="flex gap-6 text-xs text-gray-400 flex-shrink-0">
          <span>{run.scanned_count} scanned</span>
          <span className="text-yellow-400">{run.candidate_count} candidates</span>
          <span className="text-green-400">{run.actioned_count} actioned</span>
          {run.error_count > 0 && <span className="text-red-400">{run.error_count} errors</span>}
          <span>{formatBytes(run.bytes_freed)} freed</span>
        </div>
        <div className="text-xs text-gray-500 flex-shrink-0 w-32 text-right">
          {formatDate(run.started_at)}
        </div>
        {expanded
          ? <ChevronDown size={14} className="text-gray-400 flex-shrink-0" />
          : <ChevronRight size={14} className="text-gray-400 flex-shrink-0" />}
      </button>

      {expanded && detail && (
        <div className="border-t border-gray-800 overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="bg-gray-800/50">
              <tr>
                <th className="text-left px-4 py-2 text-gray-400 font-medium">Movie</th>
                <th className="text-left px-4 py-2 text-gray-400 font-medium">Decision</th>
                <th className="text-left px-4 py-2 text-gray-400 font-medium">Reason</th>
                <th className="text-left px-4 py-2 text-gray-400 font-medium">Watched</th>
                <th className="text-left px-4 py-2 text-gray-400 font-medium">Size</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800/50">
              {detail.items.map((item) => (
                <tr key={item.id} className="hover:bg-gray-900/30">
                  <td className="px-4 py-2 text-gray-300">
                    {item.title} {item.year ? `(${item.year})` : ''}
                  </td>
                  <td className="px-4 py-2">
                    <span className={cn('badge', {
                      'badge-blue': item.decision === 'quarantined',
                      'badge-red': item.decision === 'deleted' || item.decision === 'error',
                      'badge-gray': item.decision === 'skipped',
                    })}>
                      {item.decision}
                    </span>
                  </td>
                  <td className="px-4 py-2 text-gray-400 max-w-xs truncate">{item.reason}</td>
                  <td className="px-4 py-2 text-gray-400 whitespace-nowrap">
                    {formatDate(item.viewed_at)}
                  </td>
                  <td className="px-4 py-2 text-gray-400 whitespace-nowrap">
                    {formatBytes(item.file_size_bytes)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {run.error_message && (
            <div className="p-4 border-t border-gray-800 bg-red-900/10">
              <p className="text-xs text-red-400 font-mono">{run.error_message}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
