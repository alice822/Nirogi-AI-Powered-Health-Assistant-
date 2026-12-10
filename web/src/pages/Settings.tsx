import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Download, Trash } from '../icons'

export default function Settings() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [busy, setBusy] = useState(false)
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState<string | null>(null)

  async function exportData() {
    setError(null); setBusy(true)
    try {
      const data = await api.exportData()
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }))
      const a = document.createElement('a')
      a.href = url
      a.download = 'nirogi-my-data.json'
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not export.') } finally { setBusy(false) }
  }

  async function deleteAccount() {
    setError(null); setBusy(true)
    try {
      await api.deleteAccount()
      await logout()
      navigate('/', { replace: true })
    } catch (e) { setError(e instanceof Error ? e.message : 'Could not delete.'); setBusy(false) }
  }

  return (
    <div className="page">
      <h1>Settings</h1>
      {error && <div className="callout error" style={{ marginTop: 16 }} role="alert">{error}</div>}

      <section className="settings-section">
        <h2>Your account</h2>
        <p><b>{user?.name}</b></p>
        <p className="muted">{user?.email}</p>
      </section>

      <section className="settings-section">
        <h2>Download your data</h2>
        <p className="muted">Get a copy of your account details, every chat and every saved report as a file.</p>
        <div className="row"><button className="btn" disabled={busy} onClick={exportData}><Download size={20} />Download my data</button></div>
      </section>

      <section className="settings-section danger">
        <h2>Delete my account</h2>
        <p className="muted">
          This permanently deletes your account, every chat and every saved report. It cannot be undone. Download your data first if
          you want a copy.
        </p>
        <div className="field">
          <label htmlFor="confirm">Type DELETE to confirm</label>
          <input id="confirm" value={confirm} onChange={(e) => setConfirm(e.target.value)} autoComplete="off" />
        </div>
        <div className="row">
          <button className="btn danger" disabled={busy || confirm !== 'DELETE'} onClick={deleteAccount}><Trash size={20} />Delete everything</button>
        </div>
      </section>
    </div>
  )
}
