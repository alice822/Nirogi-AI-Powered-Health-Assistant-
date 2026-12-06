import { useRef, useState, type DragEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { Upload } from '../icons'

export default function AddReport() {
  const navigate = useNavigate()
  const input = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const [over, setOver] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function handle(file: File | undefined) {
    if (!file) return
    setError(null)
    setBusy(true)
    try {
      const analysis = await api.analyze(file)
      navigate('/app/report/new', { state: { analysis } })
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Something went wrong.')
      setBusy(false)
    }
  }

  function onDrop(e: DragEvent) {
    e.preventDefault()
    setOver(false)
    handle(e.dataTransfer.files[0])
  }

  if (busy) {
    return (
      <div className="page" style={{ textAlign: 'center', paddingTop: 80 }}>
        <div className="spinner" style={{ margin: '0 auto 24px' }} role="status" aria-label="Reading your report" />
        <h1>Reading your report…</h1>
        <p className="sub">This only takes a moment.</p>
      </div>
    )
  }

  return (
    <div className="page">
      <h1>Add a report</h1>
      <p className="sub">Upload the PDF from your lab. We read it, explain it, and show you where each result came from.</p>
      {error && <div className="callout error" role="alert" style={{ marginTop: 20 }}>{error}</div>}

      <div
        className={`drop${over ? ' over' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setOver(true) }}
        onDragLeave={() => setOver(false)}
        onDrop={onDrop}
      >
        <div className="ic"><Upload size={30} /></div>
        <h2>Drop your report here</h2>
        <p className="muted">PDF or photo, up to 10 MB. Photos are not readable yet.</p>
        <button className="btn primary" onClick={() => input.current?.click()}><Upload size={20} />Choose a file</button>
        <input ref={input} type="file" accept="application/pdf,image/*" hidden
          onChange={(e) => { handle(e.target.files?.[0]); e.target.value = '' }} />
      </div>

      <p className="muted small" style={{ marginTop: 18 }}>
        Your file is read to find the results and is not stored. You choose whether to save the
        results to your account.
      </p>
    </div>
  )
}
