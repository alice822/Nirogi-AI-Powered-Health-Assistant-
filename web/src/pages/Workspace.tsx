import { useState } from 'react'
import { Link, NavLink, Navigate, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'
import { Close, Docs, Gear, Grid, Logo, Logout, Menu, Mic, Plus } from '../icons'

export default function Workspace() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)

  if (user === undefined) {
    return <div style={{ minHeight: '100dvh', display: 'grid', placeItems: 'center' }}><div className="spinner" role="status" aria-label="Loading" /></div>
  }
  if (user === null) return <Navigate to="/login" replace />

  const link = (to: string, label: string, icon: React.ReactNode, end = false) => (
    <NavLink to={to} end={end} className={({ isActive }) => (isActive ? 'active' : '')}>{icon}{label}</NavLink>
  )

  return (
    <div className="ws">
      <div className="topbar">
        <button onClick={() => setOpen(true)} aria-label="Open menu"><Menu /></button>
        <Link to="/app" className="logo"><Logo color="#0f6b5c" size={26} />Nirogi</Link>
      </div>

      {open && <div className="scrim" onClick={() => setOpen(false)} aria-hidden="true" />}
      <aside className={`sidebar${open ? ' open' : ''}`} aria-label="Workspace menu">
        <Link to="/" className="logo"><Logo color="#0f6b5c" />Nirogi</Link>
        {open && (
          <button className="icon-btn" style={{ position: 'absolute', right: 10, top: 14 }} onClick={() => setOpen(false)} aria-label="Close menu"><Close /></button>
        )}

        <div className="nav-label">Workspace</div>
        <nav className="nav" aria-label="Workspace" onClick={() => setOpen(false)}>
          {link('/app', 'Dashboard', <Grid />, true)}
          {link('/app/add', 'Add a report', <Plus />)}
          {link('/app/reports', 'My reports', <Docs />)}
          {link('/app/ask', 'Ask Nirogi', <Mic />)}
          {link('/app/settings', 'Settings', <Gear />)}
        </nav>

        <div className="sidebar-bottom">
          <div className="early"><b>Early access.</b> Nirogi explains your reports. It does not diagnose.</div>
          <div className="who"><b>{user.name}</b><span>{user.email}</span></div>
          <button className="signout" onClick={async () => { await logout(); navigate('/') }}><Logout />Sign out</button>
        </div>
      </aside>

      <main className="main"><Outlet /></main>
    </div>
  )
}
