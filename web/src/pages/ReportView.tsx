import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import { ApiError, api } from '../api'
import {
  DISCLAIMER, doctorQuestions, formatDate, isOutside, outsideCount, spokenText, statusSentence,
} from '../format'
import { Back, Speaker, Trash } from '../icons'
import type { Analysis, SavedReport } from '../types'
import { StatusChip } from '../ui'

type Loaded = { analysis: Analysis; saved: SavedReport | null }

/** Shows a report. Either a fresh upload (route state, not saved yet) or a saved one (by id). */
export default function ReportView() {
  const { id } = useParams()
  const location = useLocation()
  const navigate = useNavigate()
  const fresh = (location.state as { analysis?: Analysis } | null)?.analysis ?? null

  const [saved, setSaved] = useState<SavedReport | null>(null)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const [actionError, setActionError] = useState<string | null>(null)

  useEffect(() => {
    if (!id) return
    api.getReport(id).then(setSaved).catch((e) => setLoadError(e instanceof ApiError ? e.message : 'Could not load this report.'))
  }, [id])

  const loaded: Loaded | null = id ? (saved ? { analysis: saved, saved } : null) : fresh ? { analysis: fresh, saved: null } : null

  if (!id && !fresh) {
    return (
      <div className="page">
        <div className="callout warn">This report is no longer open. Reports are only kept if you save them.</div>
        <Link to="/app/add" className="btn primary" style={{ marginTop: 16 }}>Add a report</Link>
      </div>
    )
  }
  if (loadError) return <div className="page"><div className="callout error">{loadError}</div><Link to="/app/reports" className="back">Back to my reports</Link></div>
  if (!loaded) return <div className="page" style={{ paddingTop: 60, display: 'grid', placeItems: 'center' }}><div className="spinner" role="status" aria-label="Loading" /></div>

  return (
    <Body
      analysis={loaded.analysis}
      saved={loaded.saved}
      busy={busy}
      error={actionError}
      onSave={async () => {
        setBusy(true); setActionError(null)
        try {
          const s = await api.saveReport(loaded.analysis)
          navigate(`/app/reports/${s.id}`, { replace: true })
        } catch (e) { setActionError(e instanceof Error ? e.message : 'Could not save.') } finally { setBusy(false) }
      }}
      onDelete={async () => {
        if (!loaded.saved || !window.confirm('Delete this saved report? This cannot be undone.')) return
        setBusy(true); setActionError(null)
        try { await api.deleteReport(loaded.saved.id); navigate('/app/reports', { replace: true }) }
        catch (e) { setActionError(e instanceof Error ? e.message : 'Could not delete.'); setBusy(false) }
      }}
    />
  )
}

function Body({ analysis, saved, busy, error, onSave, onDelete }: {
  analysis: Analysis; saved: SavedReport | null; busy: boolean; error: string | null
  onSave: () => void; onDelete: () => void
}) {
  const firstOut = Math.max(0, analysis.results.findIndex(isOutside))
  const [open, setOpen] = useState<Set<number>>(new Set([firstOut]))
  const [speaking, setSpeaking] = useState(false)
  const canSpeak = 'speechSynthesis' in window

  useEffect(() => () => { if (canSpeak) window.speechSynthesis.cancel() }, [canSpeak])

  const toggle = (i: number) => setOpen((prev) => {
    const next = new Set(prev)
    if (next.has(i)) next.delete(i); else next.add(i)
    return next
  })

  function listen() {
    if (speaking) { window.speechSynthesis.cancel(); setSpeaking(false); return }
    const u = new SpeechSynthesisUtterance(spokenText(analysis))
    u.rate = 0.85
    u.onend = () => setSpeaking(false)
    u.onerror = () => setSpeaking(false)
    window.speechSynthesis.cancel()
    window.speechSynthesis.speak(u)
    setSpeaking(true)
  }

  const head = (
    <>
      <Link to={saved ? '/app/reports' : '/app/add'} className="back"><Back size={20} />{saved ? 'My reports' : 'Add another'}</Link>
      <h1 style={{ overflowWrap: 'anywhere' }}>{analysis.filename}</h1>
      {saved && <p className="sub small">Saved {formatDate(saved.savedAt)}</p>}
    </>
  )

  if (analysis.needs_ocr) {
    return (
      <div className="page">
        {head}
        <div className="callout warn" style={{ marginTop: 20 }}>
          Reading photos and scans is not ready yet, so nothing has been guessed from this file. Please upload the PDF
          version of your report, or ask your lab for one.
        </div>
        <Link to="/app/add" className="btn primary" style={{ marginTop: 16 }}>Try another file</Link>
      </div>
    )
  }

  const out = outsideCount(analysis)
  const n = analysis.results.length

  return (
    <div className="page">
      {head}

      <div className="report-grid">
        <div>
          {n === 0 ? (
            <div className="callout warn">
              We could not find any results we can read safely in this file, so nothing has been guessed.
              {analysis.needs_review.length === 0 && ' It may not be a lab report, or its layout is one we do not support yet.'}
            </div>
          ) : (
            <div className="callout">
              <strong>{n} {n === 1 ? 'result' : 'results'}.</strong>{' '}
              {out === 0
                ? 'All are inside the range your lab printed.'
                : `${out} ${out === 1 ? 'is' : 'are'} outside the range your lab printed. That is not a diagnosis. It is a good thing to talk about with your doctor.`}
            </div>
          )}

          <div className="list" style={{ marginTop: 16 }}>
            {analysis.results.map((r, i) => (
              <div className="result" key={`${r.name}-${i}`}>
                <button aria-expanded={open.has(i)} onClick={() => toggle(i)}>
                  <span>
                    <span className="rname">{r.name}</span>
                    <span className="rval">{r.value} {r.unit}{r.ref_text ? ` · lab range ${r.ref_text}` : ''}</span>
                  </span>
                  <StatusChip status={r.status} />
                </button>
                {open.has(i) && (
                  <div className="detail">
                    <div className="inner">
                      {r.about && <div>{r.about}</div>}
                      <div><strong>{statusSentence(r)}</strong></div>
                      {r.source && <div className="muted small">Read from your report: “{r.source.text}” (page {r.source.page})</div>}
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>

          {analysis.needs_review.length > 0 && (
            <div className="callout warn" style={{ marginTop: 16 }}>
              <strong>Please check {analysis.needs_review.length === 1 ? 'this line' : 'these lines'} with your lab.</strong>{' '}
              We could not read {analysis.needs_review.length === 1 ? 'it' : 'them'} safely, so we have not explained {analysis.needs_review.length === 1 ? 'it' : 'them'}:
              <ul style={{ margin: '8px 0 0', paddingLeft: 20 }}>{analysis.needs_review.map((l, i) => <li key={i}>{l}</li>)}</ul>
            </div>
          )}
          <p className="muted small" style={{ marginTop: 20 }}>{DISCLAIMER}</p>
        </div>

        <aside className="aside" aria-label="Report actions">
          {error && <div className="callout error" role="alert">{error}</div>}
          {n > 0 && (
            <>
              <div className="card">
                <h2>Questions to ask your doctor</h2>
                <ul>{doctorQuestions(analysis).map((q) => <li key={q}>{q}</li>)}</ul>
              </div>
              {canSpeak && (
                <button className="btn primary block" onClick={listen}><Speaker size={22} />{speaking ? 'Stop' : 'Listen, slowly'}</button>
              )}
            </>
          )}
          {saved ? (
            <button className="btn danger block" disabled={busy} onClick={onDelete}><Trash size={20} />Delete this report</button>
          ) : (
            n > 0 && (
              <>
                <button className="btn block" disabled={busy} onClick={onSave}>{busy ? 'Saving…' : 'Save to my reports'}</button>
                <p className="muted small">Saved to your account, encrypted. You can delete it any time. If you leave without saving, it is not kept.</p>
              </>
            )
          )}
        </aside>
      </div>
    </div>
  )
}
