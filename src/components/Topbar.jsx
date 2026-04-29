import { IconBell } from './Icons'

export default function Topbar({ user }) {
  return (
    <div style={{
      background: 'var(--surface)', borderBottom: '1px solid var(--border)',
      padding: '13px 28px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end',
      gap: 18,
    }}>

      <div style={{ position: 'relative', cursor: 'pointer', display: 'flex' }}>
        <IconBell w={18} h={18} c="var(--text2)" />
        <span style={{
          position: 'absolute', top: -3, right: -3, width: 8, height: 8,
          background: 'var(--red)', borderRadius: '50%', border: '1.5px solid var(--surface)',
        }} />
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'pointer' }}>
        <div style={{
          width: 32, height: 32, borderRadius: '50%', background: 'var(--blue-light)',
          color: 'var(--blue-dark)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 12, fontWeight: 600,
        }}>
          {user?.initials || 'MT'}
        </div>
        <div>
          <p style={{ fontSize: 13, fontWeight: 500, lineHeight: 1.2 }}>{user?.name || 'Dr. Twala'}</p>
          <p style={{ fontSize: 11, color: 'var(--text3)', lineHeight: 1.2 }}>{user?.role || 'Radiologist'}</p>
        </div>
      </div>
    </div>
  )
}