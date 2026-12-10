export type Status = 'low' | 'high' | 'in_range' | 'unknown'

export interface Result {
  name: string
  value: number
  unit: string
  ref_low: number | null
  ref_high: number | null
  ref_text: string | null
  status: Status
  about: string | null
  source: { page: number; text: string } | null
}

/** What the server returns after reading an upload. Not saved yet. */
export interface Analysis {
  filename: string
  needs_ocr: boolean
  needs_review: string[]
  results: Result[]
}

/** A saved report, as listed. */
export interface ReportSummary {
  id: string
  savedAt: string
  filename: string
  total: number
  outside: number
}

/** A saved report, opened. */
export interface SavedReport extends Analysis, ReportSummary {}

export interface User {
  id: number
  email: string
  name: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  text: string
  createdAt?: string
  kind?: 'text' | 'report' | 'emergency' | 'medication' | 'diagnosis'
  sources?: string[]
  attachment?: { filename: string }
  report?: Analysis
  pending?: boolean
}

export interface ChatSummary {
  id: string
  title: string
  updatedAt: string
}

export interface Chat {
  id: string
  title: string
  messages: ChatMessage[]
}
