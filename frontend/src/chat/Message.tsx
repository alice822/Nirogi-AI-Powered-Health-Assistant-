import { Alert, FileIcon, Logo } from '../icons'
import type { ChatMessage } from '../types'
import Markdown from './Markdown'
import ReportCard from './ReportCard'

const SAFETY_KINDS = new Set(['emergency', 'medication', 'diagnosis'])

/** Messenger style: your messages on the right in green, Nirogi's on the left in a plain bubble. */
export default function Message({ m }: { m: ChatMessage }) {
  if (m.role === 'user') {
    return (
      <div className="row-msg mine">
        <span className="sr-only">You said:</span>
        {m.attachment && <div className="attach-chip"><FileIcon size={16} />{m.attachment.filename}</div>}
        {m.text && <div className="bubble mine">{m.text}</div>}
      </div>
    )
  }

  const safety = m.kind && SAFETY_KINDS.has(m.kind)
  return (
    <div className="row-msg theirs">
      <div className="msg-avatar" aria-hidden="true"><Logo size={16} /></div>
      <div className="theirs-body">
        <span className="sr-only">Nirogi said:</span>
        {safety ? (
          <div className={`bubble theirs safety ${m.kind}`}>
            <Alert size={18} />
            <Markdown text={m.text} />
          </div>
        ) : (
          <div className="bubble theirs"><Markdown text={m.text} /></div>
        )}
        {m.report && <ReportCard report={m.report} />}
        {m.sources && m.sources.length > 0 && (
          <div className="sources">
            <span>From your report:</span>
            {m.sources.map((s) => <code key={s}>{s}</code>)}
          </div>
        )}
      </div>
    </div>
  )
}

export function Typing() {
  return (
    <div className="row-msg theirs">
      <div className="msg-avatar" aria-hidden="true"><Logo size={16} /></div>
      <div className="bubble theirs"><div className="typing" role="status" aria-label="Nirogi is replying"><i /><i /><i /></div></div>
    </div>
  )
}
