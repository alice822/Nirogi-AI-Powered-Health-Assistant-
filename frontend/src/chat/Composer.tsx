import { useRef, useState, type KeyboardEvent } from 'react'
import { Arrow, Clip } from '../icons'

interface Props {
  onSend: (text: string) => void
  onAttach: (file: File) => void
  disabled?: boolean
  autoFocus?: boolean
  placeholder?: string
}

export default function Composer({ onSend, onAttach, disabled, autoFocus, placeholder }: Props) {
  const [text, setText] = useState('')
  const area = useRef<HTMLTextAreaElement>(null)
  const file = useRef<HTMLInputElement>(null)

  function resize() {
    const el = area.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 220)}px`
  }

  function submit() {
    const t = text.trim()
    if (!t || disabled) return
    onSend(t)
    setText('')
    requestAnimationFrame(resize)
  }

  function onKey(e: KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
      e.preventDefault()
      submit()
    }
  }

  return (
    <form className="composer" onSubmit={(e) => { e.preventDefault(); submit() }}>
      <label htmlFor="chat-input" className="sr-only">Message Nirogi</label>
      <textarea
        id="chat-input"
        ref={area}
        rows={1}
        value={text}
        autoFocus={autoFocus}
        maxLength={2000}
        placeholder={placeholder ?? 'Type your question about a report or a test…'}
        onChange={(e) => { setText(e.target.value); resize() }}
        onKeyDown={onKey}
      />
      <div className="composer-bar">
        <button type="button" className="attach-btn" onClick={() => file.current?.click()} disabled={disabled}
          aria-label="Attach a lab report" title="Attach a lab report (PDF)">
          <Clip size={18} /><span>Attach report</span>
        </button>
        <input ref={file} type="file" accept="application/pdf,image/*" hidden
          onChange={(e) => { const f = e.target.files?.[0]; if (f) onAttach(f); e.target.value = '' }} />
        <button type="submit" className="ask-btn" disabled={disabled || !text.trim()} aria-label="Send message">
          Ask<Arrow size={16} />
        </button>
      </div>
    </form>
  )
}
