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

export interface Analysis {
  filename: string
  needs_ocr: boolean
  needs_review: string[]
  results: Result[]
}

export interface SavedReport extends Analysis {
  id: string
  savedAt: string
}

export type Screen = 'home' | 'scan' | 'report' | 'reports' | 'ask'
