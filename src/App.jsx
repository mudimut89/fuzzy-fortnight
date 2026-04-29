import { useState } from 'react'
import { AuthProvider, useAuth } from './context/AuthContext'
import LoginPage    from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPage   from './pages/ForgotPage'
import DashboardPage from './pages/DashboardPage'

function AppInner() {
  const { logout } = useAuth()
  const [page, setPage] = useState('login')

  const handleLogout = () => {
    logout()
    setPage('login')
  }

  if (page === 'login')     return <LoginPage    onNavigate={setPage} />
  if (page === 'register')  return <RegisterPage onNavigate={setPage} />
  if (page === 'forgot')    return <ForgotPage   onNavigate={setPage} />
  if (page === 'dashboard') return <DashboardPage onLogout={handleLogout} />
  return <LoginPage onNavigate={setPage} />
}

export default function App() {
  return (
    <AuthProvider>
      <AppInner />
    </AuthProvider>
  )
}
