import { useRef, useState } from 'react'
import { analyzeFile } from '../api'
import { BackButton } from '../components'
import { Camera, Upload } from '../icons'
import type { Analysis } from '../types'

interface Props {
  onBack: () => void
  onDone: (a: Analysis) => void
}

export default function Scan({ onBack, onDone }: Props) {
  const pdfInput = useRef<HTMLInputElement>(null)
  const photoInput = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handle(file: File | undefined) {
    if (!file) return
    setError(null)
    setBusy(true)
    try {
      onDone(await analyzeFile(file))
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong.')
    } finally {
      setBusy(false)
    }
  }

  if (busy) {
    return (
      <div className="content" style={{ alignItems: 'center', justifyContent: 'center', gap: 20, textAlign: 'center' }}>
        <div className="spinner" role="status" aria-label="Reading your report" />
        <h1>Reading your report…</h1>
        <p className="muted">This only takes a moment.</p>
      </div>
    )
  }

  return (
    <div className="content">
      <BackButton onClick={onBack} />
      <h1 className="mt8">Add your report</h1>
      <p className="muted mt8" style={{ fontSize: 20, lineHeight: '27px' }}>
        A PDF from your lab works best. Photos are coming soon.
      </p>

      {error && <div className="callout error mt16" role="alert">{error}</div>}

      <input ref={pdfInput} type="file" accept="application/pdf" hidden
        onChange={(e) => { handle(e.target.files?.[0]); e.target.value = '' }} />
      <input ref={photoInput} type="file" accept="image/*" capture="environment" hidden
        onChange={(e) => { handle(e.target.files?.[0]); e.target.value = '' }} />

      <button className="btn primary mt24" style={{ minHeight: 68, fontSize: 24 }} onClick={() => pdfInput.current?.click()}>
        <Upload size={30} />Upload a PDF
      </button>
      <button className="btn mt12" onClick={() => photoInput.current?.click()}>
        <Camera size={26} />Take a photo
      </button>

      <p className="muted small" style={{ marginTop: 'auto', paddingTop: 24 }}>
        Your file is read to find the results and is not kept on our server. You choose whether to save the
        result on this device, and you can delete it at any time.
      </p>
    </div>
  )
}
