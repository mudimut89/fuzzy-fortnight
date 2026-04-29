import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { Btn, Card, FieldRow, InputIcon, Divider } from '../components/UI'
import { IconUserPlus, IconMail, IconLock, IconShield, IconRole, IconTable } from '../components/Icons'

const ROLES = ['Radiologist', 'Neurologist', 'Oncologist', 'Researcher', 'Administrator']

export default function RegisterPage({ onNavigate }) {
  const { register } = useAuth()
  const [form, setForm] = useState({ firstName: '', lastName: '', username: '', role: 'Radiologist', password: '', confirm: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const set = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!form.firstName || !form.lastName || !form.username || !form.password) return setError('All fields are required.')
    if (form.password.length < 8) return setError('Password must be at least 8 characters.')
    if (form.password !== form.confirm) return setError('Passwords do not match.')
    setLoading(true)
    const result = await register({
      username: form.username,
      password: form.password,
      confirmPassword: form.confirm,
      firstName: form.firstName,
      lastName: form.lastName,
      role: form.role
    })
    setLoading(false)
    if (result.error) return setError(result.error)
    onNavigate('dashboard')
  }

  return (
    <div style={{
      minHeight: '100vh', background: 'var(--bg)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24,
    }}>
      <div style={{ width: '100%', maxWidth: 440 }}>

        <div style={{ textAlign: 'center', marginBottom: 28 }}>
          <div style={{
            width: 52, height: 52, background: 'var(--blue)', borderRadius: 12,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 14px',
          }}>
            <IconTable w={26} h={26} c="#fff" />
          </div>
          <h1 style={{ fontSize: 22, fontWeight: 600 }}>NeuroSeg</h1>
          <p style={{ color: 'var(--text2)', fontSize: 13.5, marginTop: 4 }}>Create your account</p>
        </div>

        <Card style={{ padding: 28 }}>
          <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 20 }}>Register</h2>

          <form onSubmit={handleSubmit}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 14 }}>
              <FieldRow label="First name">
                <input type="text" placeholder="Melisa" value={form.firstName} onChange={set('firstName')} />
              </FieldRow>
              <FieldRow label="Last name">
                <input type="text" placeholder="Twala" value={form.lastName} onChange={set('lastName')} />
              </FieldRow>
            </div>

            <FieldRow label="Username">
              <InputIcon
                icon={<IconMail />}
                type="text"
                placeholder="Choose a username"
                value={form.username}
                onChange={set('username')}
              />
            </FieldRow>

            <FieldRow label="Role">
              <div style={{ position: 'relative' }}>
                <span style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)', color: 'var(--text3)', pointerEvents: 'none', display: 'flex', zIndex: 1 }}>
                  <IconRole />
                </span>
                <select value={form.role} onChange={set('role')} style={{ paddingLeft: 36, appearance: 'none' }}>
                  {ROLES.map(r => <option key={r}>{r}</option>)}
                </select>
              </div>
            </FieldRow>

            <FieldRow label="Password">
              <InputIcon
                icon={<IconLock />}
                type="password"
                placeholder="Minimum 8 characters"
                value={form.password}
                onChange={set('password')}
              />
            </FieldRow>

            <FieldRow label="Confirm password">
              <InputIcon
                icon={<IconShield />}
                type="password"
                placeholder="Repeat password"
                value={form.confirm}
                onChange={set('confirm')}
              />
            </FieldRow>

            {error && (
              <p style={{ fontSize: 13, color: 'var(--red)', marginBottom: 12, textAlign: 'center' }}>
                {error}
              </p>
            )}

            <Btn type="submit" full style={{ padding: '11px 18px', marginTop: 6 }}>
              <IconUserPlus w={15} h={15} />
              Create account
            </Btn>
          </form>

          <Divider />

          <p style={{ textAlign: 'center', fontSize: 13, color: 'var(--text2)' }}>
            Already have an account?{' '}
            <span
              style={{ color: 'var(--blue)', cursor: 'pointer', fontWeight: 500 }}
              onClick={() => onNavigate('login')}
            >
              Sign in
            </span>
          </p>
        </Card>
      </div>
    </div>
  )
}
