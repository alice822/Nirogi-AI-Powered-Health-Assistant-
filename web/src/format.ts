import type { Analysis, Result } from './types'

export const isOutside = (r: Result) => r.status === 'low' || r.status === 'high'
export const outsideCount = (a: Analysis) => a.results.filter(isOutside).length

export function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
}

export const DISCLAIMER =
  'Nirogi explains information printed in your report. It does not diagnose, and it is not a substitute for your doctor. If you feel very unwell, call your local emergency number.'
