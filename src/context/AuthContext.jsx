import { createContext, useContext, useState } from 'react'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)

  const login = (email, password) => {
    if (!email || !password) return { error: 'Please enter your email and password.' }
    setUser({ email, name: 'Dr. Twala', initials: 'MT', role: 'Radiologist' })
    return { success: true }
  }

  const register = (data) => {
    setUser({ email: data.email, name: `Dr. ${data.lastName}`, initials: `${data.firstName[0]}${data.lastName[0]}`.toUpperCase(), role: data.role })
    return { success: true }
  }

  const logout = () => setUser(null)

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
