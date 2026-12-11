import type { ReactNode } from 'react'

function Icon({ size = 24, stroke = 2, children }: { size?: number; stroke?: number; children: ReactNode }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={stroke}
      strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      {children}
    </svg>
  )
}

type P = { size?: number }
export const Logo = ({ size = 32, color = 'currentColor' }: P & { color?: string }) => (
  <svg width={size} height={size} viewBox="0 0 32 32" fill="none" stroke={color} strokeWidth="2.2"
    strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d="M6 26C6 14 13 7 26 6c0 13-7 20-18 20z" /><path d="M6 26 18 14" />
  </svg>
)
export const Grid = ({ size }: P) => <Icon size={size}><rect x="4" y="4" width="7" height="7" rx="1.5" /><rect x="13" y="4" width="7" height="7" rx="1.5" /><rect x="4" y="13" width="7" height="7" rx="1.5" /><rect x="13" y="13" width="7" height="7" rx="1.5" /></Icon>
export const Plus = ({ size }: P) => <Icon size={size}><circle cx="12" cy="12" r="9" /><path d="M12 8v8M8 12h8" /></Icon>
export const Docs = ({ size }: P) => <Icon size={size}><path d="M6 3h9l4 4v14H6z" /><path d="M9 12h7M9 16h7" /></Icon>
export const Mic = ({ size }: P) => <Icon size={size}><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21" /></Icon>
export const Gear = ({ size }: P) => <Icon size={size}><circle cx="12" cy="12" r="3" /><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1" /></Icon>
export const Upload = ({ size }: P) => <Icon size={size}><path d="M12 16V4M7 9l5-5 5 5M5 20h14" /></Icon>
export const Back = ({ size }: P) => <Icon size={size} stroke={2.2}><path d="M15 5l-7 7 7 7" /></Icon>
export const Speaker = ({ size }: P) => <Icon size={size}><path d="M4 9v6h4l5 4V5L8 9z" /><path d="M16.5 8.5a5 5 0 0 1 0 7" /></Icon>
export const Menu = ({ size }: P) => <Icon size={size}><path d="M4 7h16M4 12h16M4 17h16" /></Icon>
export const Close = ({ size }: P) => <Icon size={size}><path d="M6 6l12 12M18 6 6 18" /></Icon>
export const Check = ({ size }: P) => <Icon size={size} stroke={2.4}><path d="M5 12.5l4.5 4.5L19 7.5" /></Icon>
export const Lock = ({ size }: P) => <Icon size={size}><rect x="5" y="11" width="14" height="9" rx="2" /><path d="M8 11V8a4 4 0 0 1 8 0v3" /></Icon>
export const Eye = ({ size }: P) => <Icon size={size}><path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z" /><circle cx="12" cy="12" r="2.5" /></Icon>
export const Question = ({ size }: P) => <Icon size={size}><circle cx="12" cy="12" r="9" /><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 .9-1 1.7M12 17h.01" /></Icon>
export const Trash = ({ size }: P) => <Icon size={size}><path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" /></Icon>
export const Download = ({ size }: P) => <Icon size={size}><path d="M12 4v12M7 11l5 5 5-5M5 20h14" /></Icon>
export const Logout = ({ size }: P) => <Icon size={size}><path d="M9 4H5v16h4M16 8l4 4-4 4M20 12H9" /></Icon>
export const Send = ({ size }: P) => <Icon size={size} stroke={2.4}><path d="M12 19V5M6 11l6-6 6 6" /></Icon>
export const Clip = ({ size }: P) => <Icon size={size}><path d="M20 11.5 12.2 19.3a5 5 0 0 1-7.1-7.1l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7l-8.5 8.5a1.7 1.7 0 0 1-2.4-2.4l7.8-7.8" /></Icon>
export const Pencil = ({ size }: P) => <Icon size={size}><path d="M4 20h4L19 9l-4-4L4 16z" /><path d="M13.5 6.5l4 4" /></Icon>
export const FileIcon = ({ size }: P) => <Icon size={size}><path d="M6 3h8l4 4v14H6z" /><path d="M14 3v4h4" /></Icon>
export const Alert = ({ size }: P) => <Icon size={size}><path d="M12 3 2 20h20z" /><path d="M12 10v4M12 17h.01" /></Icon>
export const Clock = ({ size }: P) => <Icon size={size}><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></Icon>
export const Arrow = ({ size }: P) => <Icon size={size}><path d="M5 12h14M13 6l6 6-6 6" /></Icon>
