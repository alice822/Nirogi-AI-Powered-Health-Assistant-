import { useState, type FormEvent } from 'react'
import { Link, Navigate, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import { Logo } from '../icons'

export default function AuthPage({ mode }: { mode: 'login' | 'signup' }) {
  const { user, login, signup } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const isSignup = mode === 'signup'

  if (user) return <Navigate to="/" replace />

  async function submit(e: FormEvent) {
    e.preventDefault()
    setError(null)
    setBusy(true)
    try {
      if (isSignup) await signup(email, name, password)
      else await login(email, password)
      navigate('/', { replace: true })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="auth-page">
      <main className="auth-main">
        <div className="auth-card">
          <Link to="/" className="logo auth-logo"><Logo size={30} />Nirogi</Link>
          <h1>{isSignup ? 'Create your account' : 'Welcome back'}</h1>
          <p className="muted" style={{ marginTop: 8 }}>
            {isSignup ? 'Save your chats and reports, and come back to them any time.' : 'Log in to see your saved chats and reports.'}
          </p>

          <form onSubmit={submit}>
            {error && <div className="callout error" role="alert">{error}</div>}
            {isSignup && (
              <div className="field">
                <label htmlFor="name">Your name</label>
                <input id="name" autoComplete="name" required maxLength={100} value={name} onChange={(e) => setName(e.target.value)} />
              </div>
            )}
            <div className="field">
              <label htmlFor="email">Email</label>
              <input id="email" type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <div className="field">
              <label htmlFor="password">Password</label>
              <input id="password" type="password" required minLength={isSignup ? 8 : undefined}
                autoComplete={isSignup ? 'new-password' : 'current-password'}
                value={password} onChange={(e) => setPassword(e.target.value)} />
              {isSignup && <p className="hint">At least 8 characters. A short sentence works well.</p>}
            </div>
            <button className="btn primary block" disabled={busy}>
              {busy ? 'Please wait…' : isSignup ? 'Create account' : 'Sign in'}
            </button>
          </form>

          <p className="muted center" style={{ marginTop: 22 }}>
            {isSignup ? 'Already have an account? ' : 'New to Nirogi? '}
            <Link to={isSignup ? '/login' : '/signup'} style={{ color: 'var(--teal)', fontWeight: 700 }}>
              {isSignup ? 'Sign in' : 'Create an account'}
            </Link>
          </p>
          <p className="center small" style={{ marginTop: 14 }}><Link to="/" className="muted">Continue without an account</Link></p>
        </div>
      </main>
    </div>
  )
}
