import type { Result } from './types'

export function StatusChip({ status }: { status: Result['status'] }) {
  if (status === 'low') return <span className="chip out">Below range</span>
  if (status === 'high') return <span className="chip out">Above range</span>
  if (status === 'in_range') return <span className="chip ok">In range</span>
  return <span className="chip unk">No range</span>
}

export function CountChip({ total, outside }: { total: number; outside: number }) {
  if (total === 0) return <span className="chip unk">Not read</span>
  return outside > 0 ? <span className="chip out">{outside} to discuss</span> : <span className="chip ok">All in range</span>
}
