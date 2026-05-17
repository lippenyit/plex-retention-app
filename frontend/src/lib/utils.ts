// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Generic frontend utility functions.

import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { formatDistanceToNow, format, parseISO } from 'date-fns'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`
}

// Ensures the ISO string is parsed as UTC. SQLite returns naive datetimes
// without a timezone suffix, which date-fns would otherwise treat as local time.
function asUTC(isoString: string): string {
  return /Z|[+-]\d{2}:?\d{2}$/.test(isoString) ? isoString : isoString + 'Z'
}

export function formatRelativeDate(isoString: string | null | undefined): string {
  if (!isoString) return '—'
  try {
    return formatDistanceToNow(parseISO(asUTC(isoString)), { addSuffix: true })
  } catch {
    return isoString
  }
}

export function formatDate(isoString: string | null | undefined): string {
  if (!isoString) return '—'
  try {
    return format(parseISO(asUTC(isoString)), 'yyyy-MM-dd HH:mm')
  } catch {
    return isoString
  }
}

export function formatDateShort(isoString: string | null | undefined): string {
  if (!isoString) return '—'
  try {
    return format(parseISO(asUTC(isoString)), 'yyyy-MM-dd')
  } catch {
    return isoString
  }
}
