import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { Btn, Card, FieldRow, InputIcon } from '../components/UI'
import { IconMail, IconLock, IconArrowLeft, IconCheck } from '../components/Icons'

export default function ForgotPage({ onNavigate }) {
  const { forgotPassword } = useAuth()
  const [username, setUsername] = useState('')
  const [sent, setSent]   = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!username) return setError('Username is required')
    setLoading(true)
    const result = await forgotPassword(username)
    setLoading(false)
    if (result.error) return setError(result.error)
    setSent(true)
  }

  return (
    <div style={{
      minHeight: '100vh', background: 'var(--bg)',
      display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 24,
    }}>
      <div style={{ width: '100%', maxWidth: 380 }}>
        <div style={{
          background: 'var(--surface)', border: '1px solid var(--border)',
          borderRadius: 'var(--radius)', padding: 32,
        }}>

          {!sent ? (
            <>
              <div style={{
                width: 44, height: 44, background: 'var(--blue-light)', borderRadius: 10,
                display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: 20,
              }}>
                <IconLock w={20} h={20} c="var(--blue)" />
              </div>

              <h2 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>Reset your password</h2>
              <p style={{ color: 'var(--text2)', fontSize: 13.5, marginBottom: 24, lineHeight: 1.65 }}>
                Enter the email address linked to your account and we will send you a reset link.
              </p>

              {error && <p style={{ fontSize: 13, color: 'var(--red)', marginBottom: 12, textAlign: 'center' }}>{error}</p>}

              <form onSubmit={handleSubmit}>
                <FieldRow label="Username">
                  <InputIcon
                    icon={<IconMail />}
                    type="text"
                    placeholder="Enter your username"
                    value={username}
                    onChange={e => setUsername(e.target.value)}
                  />
                </FieldRow>

                <Btn type="submit" full style={{ padding: '11px 18px', marginBottom: 10 }}>
                  {loading ? 'Sending...' : 'Send reset link'}
                </Btn>

                <Btn
                  variant="outline"
                  full
                  style={{ padding: '10px 18px' }}
                  onClick={() => onNavigate('login')}
                >
                  <IconArrowLeft w={14} h={14} />
                  Back to sign in
                </Btn>
              </form>
            </>
          ) : (
            <>
              <div style={{
                width: 44, height: 44, background: 'var(--green-light)', borderRadius: 10,
                display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: 20,
              }}>
                <IconCheck w={20} h={20} c="var(--green)" />
              </div>

              <h2 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>Check your email</h2>
              <p style={{ color: 'var(--text2)', fontSize: 13.5, marginBottom: 24, lineHeight: 1.65 }}>
                A reset link has been sent for <strong>{username}</strong>. Check your inbox and follow the instructions.
              </p>

              <Btn
                variant="outline"
                full
                style={{ padding: '10px 18px' }}
                onClick={() => onNavigate('login')}
              >
                <IconArrowLeft w={14} h={14} />
                Back to sign in
              </Btn>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
