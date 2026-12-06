import type { Analysis, SavedReport } from './types'

// Saved reports live only in this browser (localStorage). Nothing is uploaded.
const KEY = 'nirogi.reports.v1'

export function loadReports(): SavedReport[] {
  try {
    const raw = localStorage.getItem(KEY)
    return raw ? (JSON.parse(raw) as SavedReport[]) : []
  } catch {
    return []
  }
}

function write(reports: SavedReport[]) {
  localStorage.setItem(KEY, JSON.stringify(reports))
}

export function saveReport(a: Analysis): SavedReport {
  const saved: SavedReport = { ...a, id: crypto.randomUUID(), savedAt: new Date().toISOString() }
  write([saved, ...loadReports()])
  return saved
}

export function deleteReport(id: string) {
  write(loadReports().filter((r) => r.id !== id))
}

export function deleteAllReports() {
  localStorage.removeItem(KEY)
}
