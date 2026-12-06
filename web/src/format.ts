import type { Analysis, Result } from './types'

export const isOutside = (r: Result) => r.status === 'low' || r.status === 'high'
export const outsideCount = (a: Pick<Analysis, 'results'>) => a.results.filter(isOutside).length

export function formatDate(iso: string) {
  return new Date(iso).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })
}

export const DISCLAIMER =
  'Nirogi explains information printed in your report. It does not diagnose, and it is not a substitute for your doctor. If you feel very unwell, call your local emergency number.'

export function statusSentence(r: Result): string {
  if (r.status === 'low') return 'This is below the range your lab printed. That is not a diagnosis.'
  if (r.status === 'high') return 'This is above the range your lab printed. That is not a diagnosis.'
  if (r.status === 'in_range') return 'This is inside the range your lab printed.'
  return 'Your report did not print a range we could read for this test.'
}

export function summaryText(a: Pick<Analysis, 'results'>): string {
  const n = a.results.length
  const out = outsideCount(a)
  if (n === 0) return ''
  const head = `${n} ${n === 1 ? 'result' : 'results'}.`
  if (out === 0) return `${head} All are inside the range your lab printed.`
  return `${head} ${out} ${out === 1 ? 'is' : 'are'} outside the range your lab printed. That is not a diagnosis. It is a good thing to talk about with your doctor.`
}

export function spokenText(a: Analysis): string {
  const parts = [summaryText(a)]
  for (const r of a.results.filter(isOutside)) parts.push(`${r.name} is ${r.value} ${r.unit}. ${statusSentence(r)}`)
  parts.push('Please talk to your doctor about your results.')
  return parts.join(' ')
}

export function doctorQuestions(a: Analysis): string[] {
  return [
    ...a.results.filter(isOutside).slice(0, 3).map(
      (r) => `Why might my ${r.name} be ${r.status === 'low' ? 'below' : 'above'} the lab's range?`),
    'Do I need any follow-up tests?',
    'Is there anything I should change in what I eat or do?',
  ]
}
