import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { formatDate } from '../format'
import { Docs, Mic, Plus, Upload } from '../icons'
import type { ReportSummary } from '../types'
import { CountChip } from '../ui'

export default function Dashboard() {
  const { user } = useAuth()
  const [reports, setReports] = useState<ReportSummary[] | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => { api.listReports().then(setReports).catch(() => setError(true)) }, [])

  const first = user?.name.split(' ')[0] ?? ''
  const totalResults = reports?.reduce((n, r) => n + r.total, 0) ?? 0
  const toDiscuss = reports?.reduce((n, r) => n + r.outside, 0) ?? 0

  return (
    <div className="page">
      <div className="banner dark">
        <div>
          <h1>Welcome, {first}</h1>
          <p>Add a lab report and Nirogi will explain every result in plain language.</p>
        </div>
        <Link to="/app/add" className="btn sun"><Plus size={22} />Add a report</Link>
      </div>

      <div className="stats">
        <div className="stat"><b>{reports ? reports.length : '–'}</b><span>Saved reports</span></div>
        <div className="stat"><b>{reports ? totalResults : '–'}</b><span>Results explained</span></div>
        <div className="stat"><b>{reports ? toDiscuss : '–'}</b><span>Outside lab range, to discuss with your doctor</span></div>
      </div>

      <div className="block-title">
        <h2>Recent reports</h2>
        {reports && reports.length > 3 && <Link to="/app/reports">See all</Link>}
      </div>
      {error && <div className="callout error">We could not load your reports. Please refresh the page.</div>}
      {reports && reports.length === 0 && (
        <div className="card">
          <h2>No saved reports yet</h2>
          <p className="muted" style={{ marginTop: 6 }}>Add your first report to see it here. You choose whether to save it.</p>
          <Link to="/app/add" className="btn primary" style={{ marginTop: 16 }}><Upload size={20} />Upload a report</Link>
        </div>
      )}
      <div className="list">
        {reports?.slice(0, 3).map((r) => (
          <Link key={r.id} to={`/app/reports/${r.id}`} className="item">
            <div><div className="t">{r.filename}</div><div className="m">Saved {formatDate(r.savedAt)} · {r.total} results</div></div>
            <div className="r"><CountChip total={r.total} outside={r.outside} /></div>
          </Link>
        ))}
      </div>

      <div className="block-title"><h2>Coming soon</h2></div>
      <div className="soon-grid">
        <div className="soon-card"><b><Mic size={20} />Ask by voice</b><span>Speak a question about your report and hear a clear answer.</span></div>
        <div className="soon-card"><b><Upload size={20} />Photos and scans</b><span>Take a picture of a paper report.</span></div>
        <div className="soon-card"><b><Docs size={20} />Trends over time</b><span>See how your results change between reports.</span></div>
      </div>
    </div>
  )
}
