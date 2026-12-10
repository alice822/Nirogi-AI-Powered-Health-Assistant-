import { useCallback, useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Close, Docs, Gear, Logo, Logout, Menu, Pencil, Trash } from '../icons'
import type { ChatSummary } from '../types'
import type { ShellContext } from './context'

const TITLES: Record<string, string> = { '/reports': 'My reports', '/settings': 'Settings' }

/** Dashboard layout: a sidebar with navigation and your messages, the page on the right. */
export default function Shell() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const { pathname } = useLocation()
  const currentId = pathname.match(/^\/c\/([^/]+)/)?.[1]
  const [drawer, setDrawer] = useState(false)
  const [menu, setMenu] = useState(false)
  const [chats, setChats] = useState<ChatSummary[] | null>(null)

  const refreshChats = useCallback(() => {
    api.listChats().then(setChats).catch(() => setChats([]))
  }, [])

  useEffect(() => { if (user) refreshChats() }, [user, refreshChats])

  useEffect(() => {
    if (!drawer && !menu) return
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') { setDrawer(false); setMenu(false) } }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [drawer, menu])

  if (user === undefined) {
    return <div style={{ minHeight: '100dvh', display: 'grid', placeItems: 'center' }}><div className="spinner" role="status" aria-label="Loading" /></div>
  }

  async function remove(c: ChatSummary) {
    if (!window.confirm(`Delete the chat “${c.title}”? This cannot be undone.`)) return
    await api.deleteChat(c.id).catch(() => {})
    refreshChats()
    if (c.id === currentId) navigate('/', { replace: true })
  }

  const ctx: ShellContext = { refreshChats }
  const close = () => setDrawer(false)
  const current = chats?.find((c) => c.id === currentId)
  const title = TITLES[pathname] ?? (pathname.startsWith('/reports/') ? 'Report' : current?.title ?? 'New chat')

  return (
    <div className="dash">
      {drawer && <div className="scrim" onClick={close} aria-hidden="true" />}
      <aside className={`dash-side${drawer ? ' open' : ''}`} aria-label="Navigation">
        <div className="dash-brand">
          <Link to="/" className="logo" onClick={close}><Logo size={24} />Nirogi</Link>
          <button className="icon-btn drawer-close" onClick={close} aria-label="Close menu"><Close size={20} /></button>
        </div>

        <Link to="/" className="dash-new" onClick={close}><Pencil size={18} />New chat</Link>

        {user && (
          <nav className="dash-nav" aria-label="Pages" onClick={close}>
            <NavLink to="/reports"><Docs size={18} />My reports</NavLink>
            <NavLink to="/settings"><Gear size={18} />Settings</NavLink>
          </nav>
        )}

        <div className="dash-section">Messages</div>
        {user ? (
          <nav className="dash-msgs" aria-label="Your messages" onClick={close}>
            {chats && chats.length === 0 && <p className="dash-empty">Your conversations will appear here.</p>}
            {chats?.map((c) => (
              <div key={c.id} className={`dash-msg${c.id === currentId ? ' active' : ''}`}>
                <Link to={`/c/${c.id}`} aria-current={c.id === currentId ? 'page' : undefined}>
                  <span className="m-title">{c.title}</span>
                  <span className="m-date">{new Date(c.updatedAt).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })}</span>
                </Link>
                <button className="del" onClick={(e) => { e.stopPropagation(); remove(c) }} aria-label={`Delete chat ${c.title}`}>
                  <Trash size={15} />
                </button>
              </div>
            ))}
          </nav>
        ) : (
          <>
            <div className="dash-msgs"><p className="dash-empty">Messages you send here are not saved.</p></div>
            <div className="dash-guest">
              <p>Log in to save your messages and reports, and come back to them later.</p>
              <Link to="/signup" className="btn sm brand block" onClick={close}>Sign up</Link>
              <Link to="/login" className="btn sm block" onClick={close}>Log in</Link>
            </div>
          </>
        )}

        {user && (
          <div className="dash-user">
            <span className="avatar-btn" aria-hidden="true">{user.name.slice(0, 1).toUpperCase()}</span>
            <span className="who2"><b>{user.name}</b><span>{user.email}</span></span>
          </div>
        )}
      </aside>

      <div className="dash-main">
        <header className="dash-head">
          <button className="icon-btn menu-btn" onClick={() => setDrawer(true)} aria-label="Open menu"><Menu size={22} /></button>
          <h2 className="dash-title">{title}</h2>
          <div className="appbar-right">
            {user ? (
              <div className="account">
                <button className="avatar-btn" aria-expanded={menu} aria-haspopup="menu" aria-label="Account menu"
                  onClick={() => setMenu((o) => !o)}>
                  {user.name.slice(0, 1).toUpperCase()}
                </button>
                {menu && (
                  <>
                    <div className="click-away" onClick={() => setMenu(false)} aria-hidden="true" />
                    <div className="account-menu" role="menu" onClick={() => setMenu(false)}>
                      <div className="account-who"><b>{user.name}</b><span>{user.email}</span></div>
                      <Link role="menuitem" to="/reports"><Docs size={18} />My reports</Link>
                      <Link role="menuitem" to="/settings"><Gear size={18} />Settings</Link>
                      <button role="menuitem" onClick={async () => { await logout(); navigate('/') }}><Logout size={18} />Sign out</button>
                    </div>
                  </>
                )}
              </div>
            ) : (
              <>
                <Link to="/login" className="btn sm">Log in</Link>
                <Link to="/signup" className="btn sm brand">Sign up</Link>
              </>
            )}
          </div>
        </header>
        <main className="app-main"><Outlet context={ctx} /></main>
      </div>
    </div>
  )
}
