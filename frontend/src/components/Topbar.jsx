import { useState, useRef, useEffect } from 'react'
import { IconBell } from './Icons'

const NOTIFICATIONS = [
  { id: 1, title: 'Model ready', body: 'Brain tumour classifier loaded successfully.', time: 'Just now', unread: true },
  { id: 2, title: 'Analysis complete', body: 'Scan PT-0041 processed — No tumour detected.', time: '2 min ago', unread: true },
  { id: 3, title: 'Training finished', body: 'Phase 2 fine-tuning completed. Accuracy: 91.4%.', time: '1 hr ago', unread: false },
]

export default function Topbar({ user }) {
  const [open, setOpen] = useState(false)
  const [notes, setNotes] = useState(NOTIFICATIONS)
  const ref = useRef()

  // Close dropdown when clicking outside
  useEffect(() => {
    function handler(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false)
    }
    document.addEventListener('mousedown', handler)
    return () => document.removeEventListener('mousedown', handler)
  }, [])

  const unreadCount = notes.filter(n => n.unread).length

  const markAllRead = () => setNotes(ns => ns.map(n => ({ ...n, unread: false })))

  return (
    <div style={{
      background: 'var(--surface)', borderBottom: '1px solid var(--border)',
      padding: '13px 28px', display: 'flex', alignItems: 'center', justifyContent: 'flex-end',
      gap: 18, position: 'relative', zIndex: 50,
    }}>

      {/* Bell button */}
      <div ref={ref} style={{ position: 'relative' }}>
        <div
          onClick={() => setOpen(o => !o)}
          style={{
            position: 'relative', cursor: 'pointer', display: 'flex',
            padding: 6, borderRadius: 'var(--radius-sm)',
            background: open ? 'var(--bg2)' : 'transparent',
            transition: 'background 0.12s',
          }}
          title="Notifications"
        >
          <IconBell w={18} h={18} c="var(--text2)" />
          {unreadCount > 0 && (
            <span style={{
              position: 'absolute', top: 2, right: 2, width: 8, height: 8,
              background: 'var(--red)', borderRadius: '50%',
              border: '1.5px solid var(--surface)',
            }} />
          )}
        </div>

        {/* Dropdown panel */}
        {open && (
          <div style={{
            position: 'absolute', top: 'calc(100% + 8px)', right: 0,
            width: 320, background: 'var(--surface)',
            border: '1px solid var(--border)', borderRadius: 'var(--radius)',
            boxShadow: '0 8px 32px rgba(0,0,0,0.12)',
          }}>
            {/* Header */}
            <div style={{
              display: 'flex', alignItems: 'center', justifyContent: 'space-between',
              padding: '14px 16px', borderBottom: '1px solid var(--border)',
            }}>
              <span style={{ fontWeight: 600, fontSize: 14 }}>Notifications</span>
              {unreadCount > 0 && (
                <button
                  onClick={markAllRead}
                  style={{ fontSize: 12, color: 'var(--blue)', background: 'none', border: 'none', cursor: 'pointer', fontWeight: 500 }}
                >
                  Mark all read
                </button>
              )}
            </div>

            {/* List */}
            <div style={{ maxHeight: 320, overflowY: 'auto' }}>
              {notes.map(n => (
                <div
                  key={n.id}
                  onClick={() => setNotes(ns => ns.map(x => x.id === n.id ? { ...x, unread: false } : x))}
                  style={{
                    padding: '12px 16px', borderBottom: '1px solid var(--border)',
                    background: n.unread ? 'var(--blue-light)' : 'transparent',
                    cursor: 'pointer', transition: 'background 0.1s',
                  }}
                  onMouseOver={e => e.currentTarget.style.background = 'var(--bg2)'}
                  onMouseOut={e => e.currentTarget.style.background = n.unread ? 'var(--blue-light)' : 'transparent'}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 3 }}>
                    <span style={{ fontWeight: n.unread ? 600 : 500, fontSize: 13 }}>{n.title}</span>
                    <span style={{ fontSize: 11, color: 'var(--text3)', flexShrink: 0, marginLeft: 8 }}>{n.time}</span>
                  </div>
                  <p style={{ fontSize: 12, color: 'var(--text2)', lineHeight: 1.5 }}>{n.body}</p>
                </div>
              ))}
            </div>

            <div style={{ padding: '10px 16px', textAlign: 'center' }}>
              <span style={{ fontSize: 12, color: 'var(--text3)' }}>No older notifications</span>
            </div>
          </div>
        )}
      </div>

      {/* User avatar */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, cursor: 'default' }}>
        <div style={{
          width: 32, height: 32, borderRadius: '50%', background: 'var(--blue-light)',
          color: 'var(--blue-dark)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: 12, fontWeight: 600,
        }}>
          {user?.initials || 'NS'}
        </div>
        <div>
          <p style={{ fontSize: 13, fontWeight: 500, lineHeight: 1.2 }}>{user?.name || 'Guest'}</p>
          <p style={{ fontSize: 11, color: 'var(--text3)', lineHeight: 1.2 }}>{user?.role || 'Researcher'}</p>
        </div>
      </div>
    </div>
  )
}
