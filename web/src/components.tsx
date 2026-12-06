import type { ReactNode } from 'react'
import { outsideCount } from './format'
import { Back, Docs, Home, Mic } from './icons'
import type { Analysis, Result, Screen } from './types'

export function BackButton({ onClick }: { onClick: () => void }) {
  return (
    <button className="back" onClick={onClick}>
      <Back />Back
    </button>
  )
}

export function Nav({ screen, go }: { screen: Screen; go: (s: Screen) => void }) {
  const tab = (s: Screen, label: string, icon: ReactNode, active: boolean) => (
    <button onClick={() => go(s)} aria-current={active ? 'page' : undefined}>
      {icon}{label}
    </button>
  )
  return (
    <nav className="nav" aria-label="Main">
      {tab('home', 'Home', <Home />, screen === 'home' || screen === 'scan')}
      {tab('reports', 'Reports', <Docs />, screen === 'reports' || screen === 'report')}
      {tab('ask', 'Ask', <Mic />, screen === 'ask')}
    </nav>
  )
}

export function StatusChip({ status }: { status: Result['status'] }) {
  if (status === 'low') return <span className="chip out">Below range</span>
  if (status === 'high') return <span className="chip out">Above range</span>
  if (status === 'in_range') return <span className="chip ok">In range</span>
  return <span className="chip unk">No range</span>
}

export function ReportChip({ a }: { a: Analysis }) {
  if (a.results.length === 0) return <span className="chip unk">Not read</span>
  const n = outsideCount(a)
  return n > 0 ? <span className="chip out">{n} to discuss</span> : <span className="chip ok">All in range</span>
}
