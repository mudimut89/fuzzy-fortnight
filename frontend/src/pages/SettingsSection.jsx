import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { Card, Btn, Divider, FieldRow } from '../components/UI'
import { IconCheckCircle } from '../components/Icons'

export default function SettingsSection({ onLogout }) {
  const { user } = useAuth()

  const [profile, setProfile] = useState({
    name:  user?.name  || '',
    role:  user?.role  || 'Radiologist',
    email: user?.email || '',
  })
  const [saved, setSaved] = useState(false)
  const [appOpts, setAppOpts] = useState({
    showConf: true,
    showSev:  true,
    showPre:  true,
  })

  const handleSave = () => {
    setSaved(true)
    setTimeout(() => setSaved(false), 2500)
  }

  const handleClearHistory = () => {
    if (window.confirm('Clear all local analysis history? This cannot be undone.')) {
      localStorage.removeItem('medseg_history')
      alert('Local history cleared.')
    }
  }

  const labelStyle = { fontSize: 13, fontWeight: 500, color: 'var(--text2)', marginBottom: 6, display: 'block' }
  const inputStyle = { width: '100%', padding: '9px 12px', border: '1px solid var(--border2)', borderRadius: 'var(--radius-sm)', fontSize: 13, color: 'var(--text)', background: 'var(--surface)', outline: 'none' }

  return (
    <div style={{ maxWidth: 680 }}>
      <div style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 18, fontWeight: 600 }}>Settings</h2>
        <p style={{ color: 'var(--text2)', fontSize: 13, marginTop: 3 }}>Manage your profile and application preferences</p>
      </div>

      {/* Profile */}
      <Card style={{ marginBottom: 16 }}>
        <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Profile</h3>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 14, marginBottom: 14 }}>
          <div>
            <label style={labelStyle}>Display name</label>
            <input
              style={inputStyle}
              value={profile.name}
              onChange={e => setProfile(p => ({ ...p, name: e.target.value }))}
              placeholder="Your name"
            />
          </div>
          <div>
            <label style={labelStyle}>Role</label>
            <select
              style={{ ...inputStyle, cursor: 'pointer' }}
              value={profile.role}
              onChange={e => setProfile(p => ({ ...p, role: e.target.value }))}
            >
              {['Radiologist', 'Neurologist', 'Oncologist', 'Researcher', 'Student', 'Administrator'].map(r => (
                <option key={r}>{r}</option>
              ))}
            </select>
          </div>
        </div>

        <div style={{ marginBottom: 14 }}>
          <label style={labelStyle}>Email address</label>
          <input
            style={inputStyle}
            type="email"
            value={profile.email}
            onChange={e => setProfile(p => ({ ...p, email: e.target.value }))}
            placeholder="you@example.com"
          />
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <Btn onClick={handleSave}>Save changes</Btn>
          {saved && (
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: 5, fontSize: 13, color: 'var(--green)' }}>
              <IconCheckCircle w={14} h={14} c="var(--green)" /> Saved
            </span>
          )}
        </div>
      </Card>

      {/* Application */}
      <Card style={{ marginBottom: 16 }}>
        <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 16 }}>Application</h3>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {[
            { label: 'Show confidence percentage on results', key: 'showConf' },
            { label: 'Show severity badge automatically',     key: 'showSev'  },
            { label: 'Enable preprocessing options panel',    key: 'showPre'  },
          ].map(({ label, key }) => (
            <label key={key} style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer', fontSize: 13.5, color: 'var(--text)' }}>
              <input
                type="checkbox"
                checked={appOpts[key]}
                onChange={() => setAppOpts(o => ({ ...o, [key]: !o[key] }))}
                style={{ width: 'auto', accentColor: 'var(--blue)' }}
              />
              {label}
            </label>
          ))}
        </div>
      </Card>

      {/* Backend */}
      <Card style={{ marginBottom: 16 }}>
        <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 8 }}>Backend connection</h3>
        <p style={{ fontSize: 13, color: 'var(--text2)', marginBottom: 14, lineHeight: 1.6 }}>
          The frontend expects the analysis API at{' '}
          <code style={{ background: 'var(--bg)', padding: '1px 6px', borderRadius: 4, fontSize: 12 }}>
            http://localhost:8000
          </code>
          . Start the Flask app with:
        </p>
        <div style={{ background: 'var(--bg)', borderRadius: 'var(--radius-sm)', padding: '10px 14px', fontFamily: 'monospace', fontSize: 12.5, color: 'var(--text2)', lineHeight: 1.9 }}>
          python app.py
        </div>
      </Card>

      {/* Danger zone */}
      <Card>
        <h3 style={{ fontSize: 14, fontWeight: 600, marginBottom: 4, color: 'var(--red)' }}>Danger zone</h3>
        <p style={{ fontSize: 13, color: 'var(--text2)', marginBottom: 14 }}>These actions cannot be undone.</p>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <Btn variant="danger" onClick={handleClearHistory}>Clear local history</Btn>
          <Btn variant="danger" onClick={onLogout}>Sign out</Btn>
        </div>
      </Card>
    </div>
  )
}
