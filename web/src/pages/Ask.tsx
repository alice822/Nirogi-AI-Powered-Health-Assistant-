import { Link } from 'react-router-dom'
import { Mic } from '../icons'

export default function Ask() {
  return (
    <div className="page" style={{ textAlign: 'center', paddingTop: 48 }}>
      <div className="drop" style={{ borderStyle: 'solid', borderColor: 'var(--line)' }}>
        <div className="ic"><Mic size={30} /></div>
        <span className="chip soon">Coming soon</span>
        <h2>Ask Nirogi</h2>
        <p className="muted" style={{ maxWidth: 460 }}>
          Soon you will be able to speak a question about your report, such as “what does this result mean?”, and hear a
          clear answer, based only on what is in your report.
        </p>
        <p className="muted small">For now, open a report and choose “Listen, slowly” to have it read aloud.</p>
        <Link to="/app/reports" className="btn">Go to my reports</Link>
      </div>
    </div>
  )
}
