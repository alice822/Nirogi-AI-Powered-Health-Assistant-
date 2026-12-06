import { Mic } from '../icons'

export default function Ask() {
  return (
    <div className="content" style={{ alignItems: 'center', justifyContent: 'center', textAlign: 'center', gap: 16 }}>
      <span style={{ color: 'var(--teal)' }}><Mic size={64} /></span>
      <h1>Ask Nirogi</h1>
      <p className="muted" style={{ fontSize: 20, lineHeight: '27px' }}>
        Asking questions about your report by voice is coming soon.
      </p>
      <p className="muted small">For now, add a report and tap “Listen, slowly” to hear it read aloud.</p>
    </div>
  )
}
