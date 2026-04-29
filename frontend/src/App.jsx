import { useState } from 'react'
import { AuthProvider, useAuth } from './context/AuthContext'
import LandingPage   from './pages/LandingPage'
import LoginPage    from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPage   from './pages/ForgotPage'
import DashboardPage from './pages/DashboardPage'

function AppInner() {
  const { logout } = useAuth()

  // Always start at the landing page. Dashboard is only reachable after
  // an explicit login or register action — the stored token is used for
  // API calls only, never to skip authentication.
  const [page, setPage] = useState('landing')

  const handleLogout = () => {
    logout()
    setPage('landing')
  }

  // Guard: if anything tries to render 'dashboard' without a token, redirect to login
  const navigate = (target) => {
    if (target === 'dashboard') {
      try {
        if (!localStorage.getItem('medseg_token')) {
          setPage('login')
          return
        }
      } catch { /* ignore */ }
    }
    setPage(target)
  }

  if (page === 'landing')   return <LandingPage  onNavigate={navigate} />
  if (page === 'login')     return <LoginPage    onNavigate={navigate} />
  if (page === 'register')  return <RegisterPage onNavigate={navigate} />
  if (page === 'forgot')    return <ForgotPage   onNavigate={navigate} />
  if (page === 'dashboard') return <DashboardPage onLogout={handleLogout} />
  return <LandingPage onNavigate={navigate} />
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  )
}
