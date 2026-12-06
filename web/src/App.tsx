import { Route, Routes } from 'react-router-dom'
import Ask from './pages/Ask'
import AddReport from './pages/AddReport'
import AuthPage from './pages/AuthPage'
import Dashboard from './pages/Dashboard'
import Landing from './pages/Landing'
import ReportView from './pages/ReportView'
import Reports from './pages/Reports'
import Settings from './pages/Settings'
import Workspace from './pages/Workspace'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<AuthPage mode="login" />} />
      <Route path="/signup" element={<AuthPage mode="signup" />} />
      <Route path="/app" element={<Workspace />}>
        <Route index element={<Dashboard />} />
        <Route path="add" element={<AddReport />} />
        <Route path="report/new" element={<ReportView />} />
        <Route path="reports" element={<Reports />} />
        <Route path="reports/:id" element={<ReportView />} />
        <Route path="ask" element={<Ask />} />
        <Route path="settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<Landing />} />
    </Routes>
  )
}
