import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { isOutside, outsideCount, spokenText, statusSentence } from '../format'
import { Check, FileIcon, Speaker } from '../icons'
import type { Analysis } from '../types'
import { CountChip, StatusChip } from '../ui'

/** A report shown inside a chat message: every result, expandable, with save and read-aloud. */
export default function ReportCard({ report }: { report: Analysis }) {
  const { user } = useAuth()
  const [open, setOpen] = useState<Set<number>>(new Set())
  const [savedId, setSavedId] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [speaking, setSpeaking] = useState(false)
  const canSpeak = 'speechSynthesis' in window

  useEffect(() => () => { if (canSpeak && speaking) window.speechSynthesis.cancel() }, [canSpeak, speaking])

  const toggle = (i: number) => setOpen((prev) => {
    const next = new Set(prev)
    if (next.has(i)) next.delete(i); else next.add(i)
    return next
  })

  async function save() {
    setSaving(true); setError(null)
    try { setSavedId((await api.saveReport(report)).id) }
    catch (e) { setError(e instanceof Error ? e.message : 'Could not save.') }
    finally { setSaving(false) }
  }

  function listen() {
    if (speaking) { window.speechSynthesis.cancel(); setSpeaking(false); return }
    const u = new SpeechSynthesisUtterance(spokenText(report))
    u.rate = 0.85
    u.onend = () => setSpeaking(false)
    u.onerror = () => setSpeaking(false)
    window.speechSynthesis.cancel()
    window.speechSynthesis.speak(u)
    setSpeaking(true)
  }

  return (
    <div className="rcard">
      <div className="rcard-head">
        <span className="rcard-title"><FileIcon size={20} />{report.filename}</span>
        <CountChip total={report.results.length} outside={outsideCount(report)} />
      </div>

      <div className="rcard-rows">
        {report.results.map((r, i) => (
          <div key={`${r.name}-${i}`} className={`rrow${isOutside(r) ? ' flag' : ''}`}>
            <button aria-expanded={open.has(i)} onClick={() => toggle(i)}>
              <span className="rrow-main">
                <span className="rrow-name">{r.name}</span>
                <span className="rrow-val">{r.value} {r.unit}{r.ref_text ? ` · lab range ${r.ref_text}` : ''}</span>
              </span>
              <StatusChip status={r.status} />
            </button>
            {open.has(i) && (
              <div className="rrow-detail">
                {r.about && <p>{r.about}</p>}
                <p><strong>{statusSentence(r)}</strong></p>
                {r.source && <p className="muted small">Read from your report: “{r.source.text}” (page {r.source.page})</p>}
              </div>
            )}
          </div>
        ))}
      </div>

      {report.needs_review.length > 0 && (
        <div className="callout warn small" style={{ margin: '0 14px 14px' }}>
          {report.needs_review.length} {report.needs_review.length === 1 ? 'line' : 'lines'} could not be read safely and {report.needs_review.length === 1 ? 'was' : 'were'} not explained. Please check with your lab.
        </div>
      )}

      <div className="rcard-actions">
        {canSpeak && <button className="btn sm" onClick={listen}><Speaker size={18} />{speaking ? 'Stop' : 'Listen, slowly'}</button>}
        {!user ? (
          <Link to="/login" className="btn sm">Log in to save this report</Link>
        ) : savedId ? (
          <Link to={`/reports/${savedId}`} className="btn sm"><Check size={18} />Saved. View in My reports</Link>
        ) : (
          <button className="btn sm" disabled={saving} onClick={save}>{saving ? 'Saving…' : 'Save to my reports'}</button>
        )}
        {error && <span className="small" style={{ color: 'var(--err-ink)' }}>{error}</span>}
      </div>
    </div>
  )
}
