import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import Sidebar from '../components/Sidebar'
import Topbar from '../components/Topbar'
import OverviewSection  from './OverviewSection'
import AnalyzeSection   from './AnalyzeSection'
import RecordsSection   from './RecordsSection'
import ModelSection     from './ModelSection'
import SettingsSection  from './SettingsSection'

export default function DashboardPage({ onLogout }) {
  const { user } = useAuth()
  const [section, setSection] = useState('overview')

  const sections = {
    overview: <OverviewSection onNewScan={() => setSection('analyze')} />,
    analyze:  <AnalyzeSection />,
    records:  <RecordsSection />,
    model:    <ModelSection />,
    settings: <SettingsSection onLogout={onLogout} />,
  }

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: 'var(--bg)' }}>
      <Sidebar active={section} onChange={setSection} onLogout={onLogout} />

      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0 }}>
        <Topbar user={user} />
        <div style={{ flex: 1, padding: 28, overflowY: 'auto' }}>
          {sections[section]}
        </div>
      </div>
    </div>
  )
}
