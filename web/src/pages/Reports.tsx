import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { formatDate } from '../format'
import { Trash } from '../icons'
import type { ReportSummary } from '../types'
import { CountChip } from '../ui'

export default function Reports() {
  const [reports, setReports] = useState<ReportSummary[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => { api.listReports().then(setReports).catch((e) => setError(e.message)) }, [])

  async function remove(r: ReportSummary) {
    if (!window.confirm(`Delete “${r.filename}”? This cannot be undone.`)) return
    try {
      await api.deleteReport(r.id)
      setReports((prev) => prev?.filter((x) => x.id !== r.id) ?? null)
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not delete.') }
  }

  return (
    <div className="page">
      <h1>My reports</h1>
      <p className="sub">Your saved reports, newest first. Only you can see them.</p>
      {error && <div className="callout error" style={{ marginTop: 16 }} role="alert">{error}</div>}

      {reports && reports.length === 0 && (
        <div className="card" style={{ marginTop: 20 }}>
          <h2>You have not saved any reports yet</h2>
          <p className="muted" style={{ marginTop: 6 }}>After you read a report, choose “Save to my reports” to keep it here.</p>
          <Link to="/app/add" className="btn primary" style={{ marginTop: 16 }}>Add a report</Link>
        </div>
      )}

      <div className="list" style={{ marginTop: 20 }}>
        {reports?.map((r) => (
          <div key={r.id} className="item">
            <Link to={`/app/reports/${r.id}`} style={{ flex: 1, textDecoration: 'none', minWidth: 0 }}>
              <div className="t">{r.filename}</div>
              <div className="m">Saved {formatDate(r.savedAt)} · {r.total} results</div>
            </Link>
            <div className="r">
              <CountChip total={r.total} outside={r.outside} />
              <button className="icon-btn" onClick={() => remove(r)} aria-label={`Delete ${r.filename}`}><Trash size={20} /></button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
