import { Divider } from './UI'
import {
  IconGrid, IconScan, IconFile, IconBrain,
  IconSettings, IconLogout, IconTable,
} from './Icons'

const NAV = [
  { id: 'overview',  label: 'Overview',        icon: IconGrid },
  { id: 'analyze',   label: 'New analysis',     icon: IconScan },
  { id: 'records',   label: 'Patient records',  icon: IconFile },
  { id: 'model',     label: 'Model info',       icon: IconBrain },
]

export default function Sidebar({ active, onChange, onLogout }) {
  return (
    <div style={{
      width: 220, flexShrink: 0, background: 'var(--surface)',
      borderRight: '1px solid var(--border)', minHeight: '100vh',
      padding: '20px 12px', display: 'flex', flexDirection: 'column',
    }}>

      <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '4px 10px', marginBottom: 24 }}>
        <div style={{
          width: 34, height: 34, background: 'var(--blue)', borderRadius: 8,
          display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0,
        }}>
          <IconTable w={18} h={18} c="#fff" />
        </div>
        <span style={{ fontWeight: 600, fontSize: 15.5 }}>NeuroSeg</span>
      </div>

      <div style={{ marginBottom: 6 }}>
        <p style={{ fontSize: 11, fontWeight: 500, color: 'var(--text3)', padding: '0 10px', marginBottom: 4, letterSpacing: '0.06em' }}>
          MAIN
        </p>
        {NAV.map(({ id, label, icon: Icon }) => {
          const isActive = active === id
          return (
            <div
              key={id}
              onClick={() => onChange(id)}
              style={{
                display: 'flex', alignItems: 'center', gap: 10,
                padding: '9px 12px', borderRadius: 'var(--radius-sm)',
                cursor: 'pointer', fontSize: 13.5, fontWeight: 500,
                color: isActive ? 'var(--blue)' : 'var(--text2)',
                background: isActive ? 'var(--blue-light)' : 'transparent',
                transition: 'background 0.12s, color 0.12s',
                marginBottom: 2,
              }}
              onMouseOver={e => { if (!isActive) e.currentTarget.style.background = 'var(--bg2)' }}
              onMouseOut={e => { if (!isActive) e.currentTarget.style.background = 'transparent' }}
            >
              <Icon w={16} h={16} c={isActive ? 'var(--blue)' : 'var(--text2)'} />
              {label}
            </div>
          )
        })}
      </div>

      <div style={{ marginTop: 'auto' }}>
        <Divider style={{ margin: '12px 0' }} />
        <p style={{ fontSize: 11, fontWeight: 500, color: 'var(--text3)', padding: '0 10px', marginBottom: 4, letterSpacing: '0.06em' }}>
          ACCOUNT
        </p>
        <div
          onClick={() => onChange('settings')}
          style={{
            display: 'flex', alignItems: 'center', gap: 10,
            padding: '9px 12px', borderRadius: 'var(--radius-sm)',
            cursor: 'pointer', fontSize: 13.5, fontWeight: 500,
            color: active === 'settings' ? 'var(--blue)' : 'var(--text2)',
            background: active === 'settings' ? 'var(--blue-light)' : 'transparent',
            marginBottom: 2,
          }}
          onMouseOver={e => { if (active !== 'settings') e.currentTarget.style.background = 'var(--bg2)' }}
          onMouseOut={e => { if (active !== 'settings') e.currentTarget.style.background = 'transparent' }}
        >
          <IconSettings w={16} h={16} c={active === 'settings' ? 'var(--blue)' : 'var(--text2)'} />
          Settings
        </div>
        <div
          onClick={onLogout}
          style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '9px 12px', borderRadius: 'var(--radius-sm)', cursor: 'pointer', fontSize: 13.5, fontWeight: 500, color: 'var(--red)' }}
          onMouseOver={e => e.currentTarget.style.background = 'var(--red-light)'}
          onMouseOut={e => e.currentTarget.style.background = 'transparent'}
        >
          <IconLogout w={16} h={16} c="var(--red)" />
          Sign out
        </div>
      </div>
    </div>
  )
}
