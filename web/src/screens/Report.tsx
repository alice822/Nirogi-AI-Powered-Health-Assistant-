import { useEffect, useState } from 'react'
import { BackButton, StatusChip } from '../components'
import { DISCLAIMER, formatDate, isOutside, outsideCount } from '../format'
import { Speaker } from '../icons'
import type { Analysis, Result } from '../types'

interface Props {
  analysis: Analysis
  isSaved: boolean
  onBack: () => void
  onSave: () => void
  onDelete: () => void
  onAnother: () => void
}

function statusSentence(r: Result): string {
  if (r.status === 'low') return "This is below the range your lab printed. That is not a diagnosis."
  if (r.status === 'high') return "This is above the range your lab printed. That is not a diagnosis."
  if (r.status === 'in_range') return 'This is inside the range your lab printed.'
  return 'Your report did not print a range we could read for this test.'
}

function summaryText(a: Analysis): string {
  const n = a.results.length
  const out = outsideCount(a)
  if (n === 0) return ''
  const head = `${n} ${n === 1 ? 'result' : 'results'}.`
  if (out === 0) return `${head} All are inside the range your lab printed.`
  return `${head} ${out} ${out === 1 ? 'is' : 'are'} outside the range your lab printed. That is not a diagnosis. It is a good thing to talk about with your doctor.`
}

function spokenText(a: Analysis): string {
  const parts = [summaryText(a)]
  for (const r of a.results.filter(isOutside)) {
    parts.push(`${r.name} is ${r.value} ${r.unit}. ${statusSentence(r)}`)
  }
  parts.push('Please talk to your doctor about your results.')
  return parts.join(' ')
}

export default function Report({ analysis, isSaved, onBack, onSave, onDelete, onAnother }: Props) {
  const firstOut = Math.max(0, analysis.results.findIndex(isOutside))
  const [open, setOpen] = useState<Set<number>>(new Set([firstOut]))
  const [speaking, setSpeaking] = useState(false)
  const canSpeak = typeof window !== 'undefined' && 'speechSynthesis' in window

  useEffect(() => () => { if (canSpeak) window.speechSynthesis.cancel() }, [canSpeak])

  function toggle(i: number) {
    setOpen((prev) => {
      const next = new Set(prev)
      if (next.has(i)) next.delete(i)
      else next.add(i)
      return next
    })
  }

  function listen() {
    if (speaking) {
      window.speechSynthesis.cancel()
      setSpeaking(false)
      return
    }
    const u = new SpeechSynthesisUtterance(spokenText(analysis))
    u.rate = 0.85
    u.onend = () => setSpeaking(false)
    u.onerror = () => setSpeaking(false)
    window.speechSynthesis.cancel()
    window.speechSynthesis.speak(u)
    setSpeaking(true)
  }

  const header = (
    <>
      <BackButton onClick={onBack} />
      <h1 className="mt8" style={{ wordBreak: 'break-word' }}>{analysis.filename}</h1>
    </>
  )

  // Photos and scans: not supported yet.
  if (analysis.needs_ocr) {
    return (
      <div className="content">
        {header}
        <div className="callout warn mt16">
          Reading photos and scans is not ready yet, so we have not guessed anything from this file. Please upload
          the PDF version of your report, or ask your lab for one.
        </div>
        <button className="btn primary mt16" onClick={onAnother}>Try another file</button>
      </div>
    )
  }

  const out = outsideCount(analysis)
  const questions = [
    ...analysis.results.filter(isOutside).slice(0, 3).map(
      (r) => `Why might my ${r.name} be ${r.status === 'low' ? 'below' : 'above'} the lab's range?`),
    'Do I need any follow-up tests?',
    'Is there anything I should change in what I eat or do?',
  ]

  return (
    <div className="content">
      {header}
      {isSaved && 'savedAt' in analysis && (
        <p className="muted small mt8">Saved on this device · {formatDate(String((analysis as { savedAt: string }).savedAt))}</p>
      )}

      {analysis.results.length === 0 ? (
        <div className="callout warn mt16">
          We could not find any results we can read safely in this file. Nothing has been guessed.
          {analysis.needs_review.length === 0 && ' It may not be a lab report, or its layout is one we do not support yet.'}
        </div>
      ) : (
        <div className="callout mt16">
          <strong>{analysis.results.length} {analysis.results.length === 1 ? 'result' : 'results'}.</strong>{' '}
          {out === 0
            ? 'All are inside the range your lab printed.'
            : `${out} ${out === 1 ? 'is' : 'are'} outside the range your lab printed. That is not a diagnosis. It is a good thing to talk about with your doctor.`}
        </div>
      )}

      <div className="stack mt16" style={{ gap: 12 }}>
        {analysis.results.map((r, i) => {
          const isOpen = open.has(i)
          return (
            <div className="result" key={`${r.name}-${i}`}>
              <button aria-expanded={isOpen} onClick={() => toggle(i)}>
                <span>
                  <span className="rname">{r.name}</span>
                  <span className="rval">{r.value} {r.unit}{r.ref_text ? ` · lab range ${r.ref_text}` : ''}</span>
                </span>
                <StatusChip status={r.status} />
              </button>
              {isOpen && (
                <div className="detail">
                  <div className="inner">
                    {r.about && <div>{r.about}</div>}
                    <div><strong>{statusSentence(r)}</strong></div>
                    {r.source && (
                      <div className="muted small">Read from your report: “{r.source.text}” (page {r.source.page})</div>
                    )}
                  </div>
                </div>
              )}
            </div>
          )
        })}
      </div>

      {analysis.needs_review.length > 0 && (
        <div className="callout warn mt16">
          <strong>Please check these with your lab.</strong> We could not read {analysis.needs_review.length === 1 ? 'this line' : 'these lines'} safely, so we have not explained {analysis.needs_review.length === 1 ? 'it' : 'them'}:
          <ul style={{ margin: '8px 0 0', paddingLeft: 20, fontSize: 17 }}>
            {analysis.needs_review.map((l, i) => <li key={i}>{l}</li>)}
          </ul>
        </div>
      )}

      {analysis.results.length > 0 && (
        <>
          <div className="card mt16">
            <h2>Questions to ask your doctor</h2>
            <ul>{questions.map((q) => <li key={q}>{q}</li>)}</ul>
          </div>

          {canSpeak && (
            <button className="btn primary mt16" style={{ minHeight: 64 }} onClick={listen}>
              <Speaker />{speaking ? 'Stop' : 'Listen, slowly'}
            </button>
          )}

          {isSaved ? (
            <button className="btn danger mt12" onClick={onDelete}>Delete this saved report</button>
          ) : (
            <button className="btn mt12" onClick={onSave}>Save to my reports</button>
          )}
          {!isSaved && <p className="muted small mt8">Saved only on this device. You can delete it any time.</p>}
        </>
      )}

      <button className="btn mt12" onClick={onAnother}>Add another report</button>
      <p className="muted small mt16" style={{ paddingBottom: 8 }}>{DISCLAIMER}</p>
    </div>
  )
}
