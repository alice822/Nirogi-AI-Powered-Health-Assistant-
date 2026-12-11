import type { ReactNode } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth'
import ChatPage from './chat/ChatPage'
import Shell from './chat/Shell'
import AuthPage from './pages/AuthPage'
import ReportView from './pages/ReportView'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

/** Pages that only make sense with an account. Guests are sent to sign in. */
function Private({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  if (user === undefined) return null
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/signup" element={<AuthPage mode="signup" />} />
      <Route path="/" element={<Shell />}>
        <Route index element={<ChatPage />} />
        <Route path="c/:id" element={<Private><ChatPage /></Private>} />
        <Route path="reports" element={<Private><Reports /></Private>} />
        <Route path="reports/:id" element={<Private><ReportView /></Private>} />
        <Route path="settings" element={<Private><Settings /></Private>} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
