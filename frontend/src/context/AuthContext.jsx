import { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

function getStoredToken() {
  try {
    return localStorage.getItem('medseg_token');
  } catch {
    return null;
  }
}

function setStoredToken(token) {
  try {
    if (!token) {
      localStorage.removeItem('medseg_token');
    } else {
      localStorage.setItem('medseg_token', token);
    }
  } catch {
    // ignore
  }
}

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(getStoredToken())

  useEffect(() => {
    if (token) {
      // Set axios default header
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    } else {
      delete axios.defaults.headers.common['Authorization']
    }
  }, [token])

  const login = async (username, password) => {
    if (!username || !password) return { error: 'Please enter your username and password.' }
    
    const formData = new FormData()
    formData.append('username', username.trim())
    formData.append('password', password)

    try {
      const response = await axios.post(`${API_URL}/auth/login`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      const accessToken = response.data?.access_token
      if (!accessToken) {
        throw new Error('No token returned')
      }
      setStoredToken(accessToken)
      setToken(accessToken)
      setUser({ username, name: 'Dr. User', initials: username.substring(0, 2).toUpperCase(), role: 'Radiologist' })
      return { success: true }
    } catch (err) {
      return { error: err.response?.data?.detail || 'Login failed' }
    }
  }

  const register = async (data) => {
    if (!data.username || !data.password) return { error: 'All fields are required.' }
    
    if (data.password !== data.confirmPassword) {
      return { error: 'Passwords do not match' }
    }

    const rules = {
      length: data.password.length >= 8,
      lower: /[a-z]/.test(data.password),
      upper: /[A-Z]/.test(data.password),
      number: /[0-9]/.test(data.password),
      symbol: /[^A-Za-z0-9]/.test(data.password)
    }
    const allPass = Object.values(rules).every(Boolean)
    if (!allPass) {
      return { error: 'Password does not meet the requirements' }
    }

    const formData = new FormData()
    formData.append('username', data.username.trim())
    formData.append('password', data.password)
    formData.append('confirm_password', data.confirmPassword)

    try {
      const response = await axios.post(`${API_URL}/auth/register`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      const accessToken = response.data?.access_token
      if (!accessToken) {
        throw new Error('No token returned')
      }
      setStoredToken(accessToken)
      setToken(accessToken)
      setUser({ username: data.username, name: `Dr. ${data.lastName || 'User'}`, initials: `${(data.firstName || data.username)[0]}${(data.lastName || data.username)[0]}`.toUpperCase(), role: data.role || 'Radiologist' })
      return { success: true }
    } catch (err) {
      return { error: err.response?.data?.detail || 'Registration failed' }
    }
  }

  const forgotPassword = async (username) => {
    if (!username) return { error: 'Username is required' }
    
    const formData = new FormData()
    formData.append('username', username.trim())

    try {
      const response = await axios.post(`${API_URL}/auth/forgot-password`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return { success: true, data: response.data }
    } catch (err) {
      return { error: err.response?.data?.detail || 'Failed to request reset' }
    }
  }

  const resetPassword = async (resetToken, newPassword, confirmPassword) => {
    if (!resetToken.trim()) return { error: 'Reset token is required' }
    if (newPassword !== confirmPassword) return { error: 'Passwords do not match' }

    const rules = {
      length: newPassword.length >= 8,
      lower: /[a-z]/.test(newPassword),
      upper: /[A-Z]/.test(newPassword),
      number: /[0-9]/.test(newPassword),
      symbol: /[^A-Za-z0-9]/.test(newPassword)
    }
    const allPass = Object.values(rules).every(Boolean)
    if (!allPass) {
      return { error: 'Password does not meet the requirements' }
    }

    const formData = new FormData()
    formData.append('reset_token', resetToken.trim())
    formData.append('new_password', newPassword)
    formData.append('confirm_password', confirmPassword)

    try {
      await axios.post(`${API_URL}/auth/reset-password`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      return { success: true }
    } catch (err) {
      return { error: err.response?.data?.detail || 'Failed to reset password' }
    }
  }

  const logout = () => {
    setStoredToken(null)
    setToken(null)
    setUser(null)
    delete axios.defaults.headers.common['Authorization']
  }

  return (
    <AuthContext.Provider value={{ user, token, login, register, logout, forgotPassword, resetPassword }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
