import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../auth'
import { Logo } from '../icons'
import type { ChatMessage } from '../types'
import Composer from './Composer'
import { useShell } from './context'
import Message, { Typing } from './Message'

const SEEN_KEY = 'nirogi_seen'

/** A gentle wish for returning visitors. Changes once a day. */
const WISHES = [
  'Wishing you good health and peace of mind.',
  'Take a deep breath. We’ll go through it together, one step at a time.',
  'May you and your family stay healthy and happy.',
  'Rest well, drink water, and be kind to yourself today.',
  'Every report is a step towards understanding your health better.',
]

function hasVisited() {
  try { return localStorage.getItem(SEEN_KEY) === '1' } catch { return false }
}

function markVisited() {
  try { localStorage.setItem(SEEN_KEY, '1') } catch { /* private mode: fine to skip */ }
}

/** One conversation. With no id in the URL it is a new, empty chat. */
export default function ChatPage() {
  const { id } = useParams()
  const location = useLocation()
  // "New chat" links to the page you are on, so a fresh location key starts a fresh chat.
  return <Chat key={id ?? `new-${location.key}`} chatId={id ?? null} />
}

function Chat({ chatId }: { chatId: string | null }) {
  const { user } = useAuth()
  const { refreshChats } = useShell()
  const navigate = useNavigate()
  const location = useLocation()
  const carried = (location.state as { messages?: ChatMessage[] } | null)?.messages

  const [messages, setMessages] = useState<ChatMessage[]>(carried ?? [])
  const [loading, setLoading] = useState(Boolean(chatId && !carried))
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const bottom = useRef<HTMLDivElement>(null)
  const [firstVisit] = useState(() => !hasVisited())
  const [dragging, setDragging] = useState(false)
  const [wish] = useState(() => WISHES[Math.floor(Date.now() / 86_400_000) % WISHES.length])

  // Always load the saved chat. Carried messages (from the first send) only avoid a blank flash;
  // browsers keep history state across reloads, so it can be stale.
  useEffect(() => {
    if (!chatId) return
    api.getChat(chatId)
      .then((c) => setMessages(c.messages))
      .catch((e) => setError(e instanceof Error ? e.message : 'Could not open this chat.'))
      .finally(() => setLoading(false))
  }, [chatId])

  useLayoutEffect(() => { bottom.current?.scrollIntoView({ block: 'end' }) }, [messages, busy])

  const guest = !user
  const latestReport = [...messages].reverse().find((m) => m.report)?.report

  async function run(optimistic: ChatMessage, call: (id: string) => Promise<{ messages: ChatMessage[] }>) {
    setError(null)
    setBusy(true)
    setMessages((m) => [...m, optimistic])
    markVisited()
    try {
      if (guest) {
        // Guests: nothing is saved. The conversation lives only in this page.
        const { messages: added } = await call('')
        setMessages([...messages, ...added])
        return
      }
      const id = chatId ?? (await api.createChat()).id
      const { messages: added } = await call(id)
      const next = [...messages, ...added]
      setMessages(next)
      if (!chatId) navigate(`/c/${id}`, { replace: true, state: { messages: next } })
      refreshChats()
    } catch (e) {
      setMessages((m) => m.filter((x) => x.id !== optimistic.id))
      setError(e instanceof Error ? e.message : 'Something went wrong. Please try again.')
    } finally {
      setBusy(false)
    }
  }

  const send = (text: string) =>
    run({ id: `tmp-${Date.now()}`, role: 'user', text, pending: true }, (id) => (guest ? api.guestMessage(text, latestReport) : api.sendMessage(id, text)))

  const attach = (file: File) =>
    run({ id: `tmp-${Date.now()}`, role: 'user', text: '', attachment: { filename: file.name }, pending: true },
      (id) => (guest ? api.guestAttach(file) : api.attachReport(id, file)))

  const empty = !loading && messages.length === 0
  const first = user?.name.split(' ')[0] ?? ''

  if (empty) {
    return (
      <div className="chat">
        <div
          className={`thread welcome-area${dragging ? ' dragging' : ''}`}
          onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
          onDragLeave={(e) => { if (e.currentTarget === e.target) setDragging(false) }}
          onDrop={(e) => { e.preventDefault(); setDragging(false); const f = e.dataTransfer.files[0]; if (f && !busy) attach(f) }}
        >
          <div className="welcome">
            <div className="welcome-mark" aria-hidden="true"><Logo size={26} /></div>
            {firstVisit ? (
              <>
                <p className="welcome-hi">Namaste{first ? `, ${first}` : ''} 🙏</p>
                <h1>Welcome to Nirogi</h1>
                <p className="wish">Wishing you and your family good health and peace of mind.</p>
                <p className="welcome-sub">Attach a lab report or ask about any test, and I’ll explain it in plain, simple words.</p>
              </>
            ) : (
              <>
                <p className="welcome-hi">{first ? `Welcome back, ${first}` : 'Welcome back'}</p>
                <h1>Let’s look at your health, together</h1>
                <p className="wish">{wish}</p>
              </>
            )}
          </div>
        </div>
        <div className="composer-wrap">
          {error && <div className="callout error" role="alert" style={{ marginBottom: 10 }}>{error}</div>}
          <Composer onSend={send} onAttach={attach} disabled={busy} autoFocus />
          <p className="fineprint">
            {guest ? 'This chat is not saved. Log in to keep it. ' : ''}Nirogi explains your reports. It does not diagnose. Check anything important with your doctor.
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="chat">
      <div className="thread" aria-live="polite">
        <div className="thread-inner">
          {loading && <div style={{ display: 'grid', placeItems: 'center', padding: 40 }}><div className="spinner" role="status" aria-label="Loading chat" /></div>}
          {messages.map((m) => <Message key={m.id} m={m} />)}
          {busy && <Typing />}
          <div ref={bottom} />
        </div>
      </div>
      <div className="composer-wrap">
        {error && <div className="callout error" role="alert" style={{ marginBottom: 10 }}>{error}</div>}
        <Composer onSend={send} onAttach={attach} disabled={busy || loading} autoFocus />
        <p className="fineprint">
          {guest ? 'This chat is not saved. Log in to keep it. ' : ''}Nirogi explains your reports. It does not diagnose. Check anything important with your doctor.
        </p>
      </div>
    </div>
  )
}
