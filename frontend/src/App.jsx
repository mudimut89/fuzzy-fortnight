import { useState } from 'react'
import { AuthProvider, useAuth } from './context/AuthContext'
import LandingPage   from './pages/LandingPage'
import LoginPage    from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPage   from './pages/ForgotPage'
import DashboardPage from './pages/DashboardPage'

function AppInner() {
  const { logout } = useAuth()

  // If a token is already stored from a previous session, go straight to dashboard.
  // Otherwise show the landing page (not the login form).
  const [page, setPage] = useState(() => {
    try {
      return localStorage.getItem('medseg_token') ? 'dashboard' : 'landing'
    } catch {
      return 'landing'
    }
  })

  const handleLogout = () => {
    logout()
    setPage('landing')
  }

  if (page === 'landing')   return <LandingPage  onNavigate={setPage} />
  if (page === 'login')     return <LoginPage    onNavigate={setPage} />
  if (page === 'register')  return <RegisterPage onNavigate={setPage} />
  if (page === 'forgot')    return <ForgotPage   onNavigate={setPage} />
  if (page === 'dashboard') return <DashboardPage onLogout={handleLogout} />
  return <LandingPage onNavigate={setPage} />
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  )
}
