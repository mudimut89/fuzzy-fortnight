export function Btn({ children, variant = 'primary', full, style, ...props }) {
  const base = {
    display: 'inline-flex', alignItems: 'center', justifyContent: 'center',
    gap: 8, padding: '10px 18px', borderRadius: 'var(--radius-sm)',
    fontSize: 14, fontWeight: 500, border: 'none', cursor: 'pointer',
    transition: 'opacity 0.15s, transform 0.1s', width: full ? '100%' : undefined,
    ...style,
  }
  const variants = {
    primary: { background: 'var(--blue)', color: '#fff' },
    outline: { background: 'transparent', border: '1.5px solid var(--border2)', color: 'var(--text)' },
    ghost:   { background: 'transparent', border: 'none', color: 'var(--text2)' },
    danger:  { background: 'var(--red-light)', border: 'none', color: 'var(--red)' },
  }
  return (
    <button
      style={{ ...base, ...variants[variant] }}
      onMouseOver={e => { if (variant === 'primary') e.currentTarget.style.opacity = '0.88' }}
      onMouseOut={e => { if (variant === 'primary') e.currentTarget.style.opacity = '1' }}
      onMouseDown={e => e.currentTarget.style.transform = 'scale(0.98)'}
      onMouseUp={e => e.currentTarget.style.transform = 'scale(1)'}
      {...props}
    >
      {children}
    </button>
  )
}

export function Badge({ children, variant = 'blue' }) {
  const variants = {
    blue:  { background: 'var(--blue-light)',  color: 'var(--blue-dark)' },
    green: { background: 'var(--green-light)', color: '#065f46' },
    amber: { background: 'var(--amber-light)', color: 'var(--amber)' },
    red:   { background: 'var(--red-light)',   color: 'var(--red)' },
    gray:  { background: 'var(--bg)',          color: 'var(--text2)', border: '1px solid var(--border)' },
  }
  return (
    <span style={{
      display: 'inline-flex', alignItems: 'center', gap: 5,
      padding: '3px 10px', borderRadius: 20, fontSize: 12, fontWeight: 500,
      ...variants[variant],
    }}>
      {children}
    </span>
  )
}

export function Card({ children, style, noPad }) {
  return (
    <div style={{
      background: 'var(--surface)', border: '1px solid var(--border)',
      borderRadius: 'var(--radius)', padding: noPad ? 0 : '20px 22px',
      overflow: noPad ? 'hidden' : undefined, ...style,
    }}>
      {children}
    </div>
  )
}

export function FieldRow({ label, children }) {
  return (
    <div style={{ marginBottom: 14 }}>
      <label style={{ display: 'block', fontSize: 13, fontWeight: 500, color: 'var(--text2)', marginBottom: 6 }}>
        {label}
      </label>
      {children}
    </div>
  )
}

export function InputIcon({ icon, ...props }) {
  return (
    <div style={{ position: 'relative' }}>
      <span style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)', color: 'var(--text3)', pointerEvents: 'none', display: 'flex' }}>
        {icon}
      </span>
      <input style={{ paddingLeft: 36 }} {...props} />
    </div>
  )
}

export function Divider({ style }) {
  return <div style={{ height: 1, background: 'var(--border)', margin: '18px 0', ...style }} />
}

export function StatCard({ label, value, sub, subColor, icon, iconBg }) {
  return (
    <div style={{ background: 'var(--surface)', border: '1px solid var(--border)', borderRadius: 'var(--radius)', padding: '16px 18px' }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <p style={{ fontSize: 12, color: 'var(--text3)', marginBottom: 4 }}>{label}</p>
          <p style={{ fontSize: 26, fontWeight: 600, lineHeight: 1.2 }}>{value}</p>
        </div>
        <div style={{ width: 40, height: 40, borderRadius: 'var(--radius-sm)', background: iconBg, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
          {icon}
        </div>
      </div>
      {sub && <p style={{ fontSize: 12, color: subColor || 'var(--text3)', marginTop: 8 }}>{sub}</p>}
    </div>
  )
}

export function ProgressBar({ value, color }) {
  return (
    <div style={{ height: 6, background: 'var(--bg)', borderRadius: 3, overflow: 'hidden' }}>
      <div style={{ height: '100%', width: `${value}%`, background: color || 'var(--blue)', borderRadius: 3 }} />
    </div>
  )
}

export function InfoBox({ children, variant = 'blue' }) {
  const map = {
    blue:  { bg: 'var(--blue-light)',  border: 'var(--blue-mid)',  color: 'var(--blue-dark)' },
    amber: { bg: 'var(--amber-light)', border: '#fde68a',          color: '#92400e' },
    green: { bg: 'var(--green-light)', border: '#6ee7b7',          color: '#065f46' },
    red:   { bg: 'var(--red-light)',   border: '#fca5a5',          color: '#991b1b' },
  }
  const v = map[variant]
  return (
    <div style={{ padding: '11px 14px', borderRadius: 'var(--radius-sm)', border: `1px solid ${v.border}`, background: v.bg, color: v.color, fontSize: 13, lineHeight: 1.6 }}>
      {children}
    </div>
  )
}
