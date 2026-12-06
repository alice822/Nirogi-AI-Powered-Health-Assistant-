import { useState } from 'react'
import { Nav } from './components'
import Ask from './screens/Ask'
import Home from './screens/Home'
import Report from './screens/Report'
import Reports from './screens/Reports'
import Scan from './screens/Scan'
import { deleteAllReports, deleteReport, loadReports, saveReport } from './storage'
import type { Analysis, SavedReport, Screen } from './types'

export default function App() {
  const [screen, setScreen] = useState<Screen>('home')
  const [current, setCurrent] = useState<Analysis | SavedReport | null>(null)
  const [saved, setSaved] = useState<SavedReport[]>(() => loadReports())

  const refresh = () => setSaved(loadReports())
  const go = (s: Screen) => { window.scrollTo(0, 0); setScreen(s) }
  const open = (a: Analysis | SavedReport) => { setCurrent(a); go('report') }
  const isSaved = current !== null && 'id' in current

  return (
    <div className="app">
      <main style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {screen === 'home' && (
          <Home recent={saved} onScan={() => go('scan')} onAsk={() => go('ask')} onOpen={open} />
        )}
        {screen === 'scan' && <Scan onBack={() => go('home')} onDone={open} />}
        {screen === 'report' && current && (
          <Report
            analysis={current}
            isSaved={isSaved}
            onBack={() => go(isSaved ? 'reports' : 'home')}
            onSave={() => { setCurrent(saveReport(current)); refresh() }}
            onDelete={() => { if ('id' in current) deleteReport(current.id); refresh(); go('reports') }}
            onAnother={() => go('scan')}
          />
        )}
        {screen === 'reports' && (
          <Reports
            reports={saved}
            onOpen={open}
            onScan={() => go('scan')}
            onDeleteAll={() => { deleteAllReports(); refresh() }}
          />
        )}
        {screen === 'ask' && <Ask />}
      </main>
      <Nav screen={screen} go={go} />
    </div>
  )
}
