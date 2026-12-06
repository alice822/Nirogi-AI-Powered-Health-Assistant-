import { Leaf, Camera, Mic } from '../icons'
import { ReportChip } from '../components'
import { formatDate } from '../format'
import type { SavedReport } from '../types'

interface Props {
  recent: SavedReport[]
  onScan: () => void
  onAsk: () => void
  onOpen: (r: SavedReport) => void
}

export default function Home({ recent, onScan, onAsk, onOpen }: Props) {
  return (
    <div className="content">
      <div className="brand"><Leaf />Nirogi</div>
      <h1 className="mt16">Hello</h1>
      <p className="muted mt8" style={{ fontSize: 20, lineHeight: '27px' }}>
        What would you like help with today?
      </p>

      <button className="action primary mt24" onClick={onScan}>
        <Camera size={44} />
        <span>
          <span className="title">Scan a report</span>
          <span className="sub">Upload a PDF or take a photo</span>
        </span>
      </button>

      <button className="action mt12" onClick={onAsk}>
        <span style={{ color: 'var(--teal)' }}><Mic size={44} /></span>
        <span>
          <span className="title">Ask Nirogi</span>
          <span className="sub">Voice questions, coming soon</span>
        </span>
      </button>

      <div className="muted mt24" style={{ fontWeight: 700, fontSize: 18 }}>Saved reports</div>
      <div className="stack mt12" style={{ gap: 12 }}>
        {recent.length === 0 && (
          <p className="muted small">Reports you save will appear here. They stay on this device.</p>
        )}
        {recent.slice(0, 2).map((r) => (
          <button key={r.id} className="row-link" onClick={() => onOpen(r)}>
            <span>
              <span className="name">{r.filename}</span>
              <span className="meta">{formatDate(r.savedAt)}</span>
            </span>
            <ReportChip a={r} />
          </button>
        ))}
      </div>
    </div>
  )
}
