import type { ReactNode } from 'react'

function Icon({ size = 28, stroke = 2, children }: { size?: number; stroke?: number; children: ReactNode }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={stroke}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {children}
    </svg>
  )
}

type P = { size?: number }
export const Leaf = ({ size = 32 }: P) => (
  <svg width={size} height={size} viewBox="0 0 32 32" fill="none" stroke="#0F6B5C" strokeWidth="2.2"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M6 26C6 14 13 7 26 6c0 13-7 20-18 20z" /><path d="M6 26 18 14" />
  </svg>
)
export const Camera = ({ size }: P) => <Icon size={size} stroke={1.8}><path d="M4 8h3l1.5-2h7L17 8h3v11H4z" /><circle cx="12" cy="13" r="3.5" /></Icon>
export const Mic = ({ size }: P) => <Icon size={size} stroke={1.8}><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21" /></Icon>
export const Upload = ({ size }: P) => <Icon size={size}><path d="M12 16V4M7 9l5-5 5 5M5 20h14" /></Icon>
export const Home = ({ size }: P) => <Icon size={size}><path d="M4 11 12 4l8 7v9H4z" /></Icon>
export const Docs = ({ size }: P) => <Icon size={size}><path d="M6 3h9l4 4v14H6z" /><path d="M9 12h7M9 16h7" /></Icon>
export const Back = ({ size }: P) => <Icon size={size} stroke={2.2}><path d="M15 5l-7 7 7 7" /></Icon>
export const Speaker = ({ size }: P) => <Icon size={size}><path d="M4 9v6h4l5 4V5L8 9z" /><path d="M16.5 8.5a5 5 0 0 1 0 7" /></Icon>
