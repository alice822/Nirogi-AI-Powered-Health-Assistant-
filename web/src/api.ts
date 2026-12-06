import type { Analysis } from './types'

export async function analyzeFile(file: File): Promise<Analysis> {
  const body = new FormData()
  body.append('file', file)
  let res: Response
  try {
    res = await fetch('/api/reports', { method: 'POST', body })
  } catch {
    throw new Error("We couldn't reach Nirogi. Please check that the server is running and try again.")
  }
  if (!res.ok) {
    let message = 'Something went wrong reading that file.'
    try {
      const data = await res.json()
      if (typeof data.detail === 'string') message = data.detail
    } catch {
      /* keep the default message */
    }
    throw new Error(message)
  }
  return (await res.json()) as Analysis
}
