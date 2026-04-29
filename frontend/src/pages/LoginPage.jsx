import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { Btn, Card, FieldRow, InputIcon, Divider } from '../components/UI'
import { IconLogin, IconMail, IconLock, IconTable } from '../components/Icons'

export default function LoginPage({ onNavigate }) {
  const { login } = useAuth()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError]       = useState('')
  const [loading, setLoading]   = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    const result = await login(username, password)
    setLoading(false)
    if (result.error) return setError(result.error)
    onNavigate('dashboard')
  }

  return (
    <div style={{
      minHeight: '100vh', background: 'var(--bg)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24,
    }}>
      <div style={{ width: '100%', maxWidth: 400 }}>

        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <div style={{
            width: 52, height: 52, background: 'var(--blue)', borderRadius: 12,
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            margin: '0 auto 14px',
          }}>
            <IconTable w={26} h={26} c="#fff" />
          </div>
          <h1 style={{ fontSize: 22, fontWeight: 600 }}>NeuroSeg</h1>
          <p style={{ color: 'var(--text2)', fontSize: 13.5, marginTop: 4 }}>
            Brain tumor segmentation & prognosis
          </p>
        </div>

        <Card style={{ padding: 28 }}>
          <h2 style={{ fontSize: 17, fontWeight: 600, marginBottom: 6 }}>Sign in</h2>
          <p style={{ color: 'var(--text2)', fontSize: 13, marginBottom: 24 }}>
            Enter your credentials to access the platform
          </p>

          <form onSubmit={handleSubmit}>
            <FieldRow label="Username">
              <InputIcon
                icon={<IconMail />}
                type="text"
                placeholder="Enter your username"
                value={username}
                onChange={e => setUsername(e.target.value)}
                autoComplete="username"
              />
            </FieldRow>

            <FieldRow label="Password">
              <InputIcon
                icon={<IconLock />}
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                autoComplete="current-password"
              />
            </FieldRow>

            <div style={{ textAlign: 'right', marginBottom: 20, marginTop: -6 }}>
              <span
                style={{ fontSize: 13, color: 'var(--blue)', cursor: 'pointer', fontWeight: 500 }}
                onClick={() => onNavigate('forgot')}
              >
                Forgot password?
              </span>
            </div>

            {error && (
              <p style={{ fontSize: 13, color: 'var(--red)', marginBottom: 12, textAlign: 'center' }}>
                {error}
              </p>
            )}

            <Btn type="submit" full style={{ padding: '11px 18px' }}>
              <IconLogin w={15} h={15} />
              Sign in
            </Btn>
          </form>

          <Divider />

          <p style={{ textAlign: 'center', fontSize: 13, color: 'var(--text2)' }}>
            No account?{' '}
            <span
              style={{ color: 'var(--blue)', cursor: 'pointer', fontWeight: 500 }}
              onClick={() => onNavigate('register')}
            >
              Create one
            </span>
          </p>
        </Card>

        <p style={{ textAlign: 'center', fontSize: 12, color: 'var(--text3)', marginTop: 20 }}>
          For authorised medical personnel only
        </p>
      </div>
    </div>
  )
}
