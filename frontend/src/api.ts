import type { Analysis, Chat, ChatMessage, ChatSummary, ReportSummary, SavedReport, User } from './types'

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(`/api${path}`, { credentials: 'same-origin', ...init })
  } catch {
    throw new ApiError(0, "We couldn't reach Nirogi. Please check your connection and try again.")
  }
  if (!res.ok) {
    let message = 'Something went wrong. Please try again.'
    try {
      const data = await res.json()
      if (typeof data.detail === 'string') message = data.detail
      else if (Array.isArray(data.detail)) message = 'Please check what you entered and try again.'
    } catch {
      /* keep the default message */
    }
    throw new ApiError(res.status, message)
  }
  if (res.status === 204) return undefined as T
  return (await res.json()) as T
}

const json = (body: unknown): RequestInit => ({
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  me: () => request<User>('/auth/me'),
  signup: (email: string, name: string, password: string) => request<User>('/auth/signup', json({ email, name, password })),
  login: (email: string, password: string) => request<User>('/auth/login', json({ email, password })),
  logout: () => request<{ ok: boolean }>('/auth/logout', { method: 'POST' }),

  analyze: (file: File) => {
    const body = new FormData()
    body.append('file', file)
    return request<Analysis>('/reports/analyze', { method: 'POST', body })
  },
  saveReport: (a: Analysis) => request<SavedReport>('/reports', json(a)),
  listReports: () => request<ReportSummary[]>('/reports'),
  getReport: (id: string) => request<SavedReport>(`/reports/${id}`),
  deleteReport: (id: string) => request<void>(`/reports/${id}`, { method: 'DELETE' }),

  listChats: () => request<ChatSummary[]>('/chats'),
  createChat: () => request<Chat>('/chats', { method: 'POST' }),
  getChat: (id: string) => request<Chat>(`/chats/${id}`),
  deleteChat: (id: string) => request<void>(`/chats/${id}`, { method: 'DELETE' }),
  sendMessage: (id: string, text: string) =>
    request<{ messages: ChatMessage[] }>(`/chats/${id}/messages`, json({ text })),
  attachReport: (id: string, file: File) => {
    const body = new FormData()
    body.append('file', file)
    return request<{ messages: ChatMessage[] }>(`/chats/${id}/attach`, { method: 'POST', body })
  },

  guestMessage: (text: string, report?: Analysis) =>
    request<{ messages: ChatMessage[] }>('/guest/messages', json({ text, report })),
  guestAttach: (file: File) => {
    const body = new FormData()
    body.append('file', file)
    return request<{ messages: ChatMessage[] }>('/guest/attach', { method: 'POST', body })
  },

  exportData: () => request<unknown>('/account/export'),
  deleteAccount: () => request<void>('/account', { method: 'DELETE' }),
}
