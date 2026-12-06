import { ReportChip } from '../components'
import { formatDate } from '../format'
import type { SavedReport } from '../types'

interface Props {
  reports: SavedReport[]
  onOpen: (r: SavedReport) => void
  onScan: () => void
  onDeleteAll: () => void
}

export default function Reports({ reports, onOpen, onScan, onDeleteAll }: Props) {
  return (
    <div className="content">
      <h1>My reports</h1>
      <p className="muted mt8" style={{ fontSize: 18, lineHeight: '24px' }}>
        Saved on this device only. Nothing is uploaded unless you add a new report.
      </p>

      <div className="stack mt16" style={{ gap: 12 }}>
        {reports.length === 0 && <div className="callout">You have not saved any reports yet.</div>}
        {reports.map((r) => (
          <button key={r.id} className="row-link" onClick={() => onOpen(r)}>
            <span>
              <span className="name" style={{ wordBreak: 'break-word' }}>{r.filename}</span>
              <span className="meta">{formatDate(r.savedAt)}</span>
            </span>
            <ReportChip a={r} />
          </button>
        ))}
      </div>

      <button className="btn primary mt24" onClick={onScan}>Add a report</button>
      {reports.length > 0 && (
        <button
          className="btn danger mt12"
          onClick={() => { if (window.confirm('Delete all saved reports from this device? This cannot be undone.')) onDeleteAll() }}
        >
          Delete all my reports
        </button>
      )}
    </div>
  )
}
