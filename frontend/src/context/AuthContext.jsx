import { createContext, useState, useEffect, useCallback } from 'react'
import { getMe } from '../api/authApi'

export const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)

  /**
   * loading: true while we're checking if a stored token is valid.
   * During this time, we show nothing (or a spinner) to prevent
   * a flash where protected content appears then disappears.
   */
  const [loading, setLoading] = useState(true)

  /**
   * On app startup, check if a token exists in localStorage.
   * If it does, validate it by calling /api/auth/me.
   * If valid → restore the user session.
   * If invalid/expired → clear storage (interceptor handles redirect).
   */
  useEffect(() => {
    const restoreSession = async () => {
      const token = localStorage.getItem('token')

      if (!token) {
        setLoading(false)
        return
      }

      try {
        const response = await getMe()
        setUser(response.data)
      } catch (error) {
        // Token is invalid or expired — clear it
        localStorage.removeItem('token')
        localStorage.removeItem('user')
      } finally {
        setLoading(false)
      }
    }

    restoreSession()
  }, [])

  /**
   * Called after successful login or signup.
   * Stores the token and sets the user in state.
   */
  const loginUser = useCallback((token, userData) => {
    localStorage.setItem('token', token)
    localStorage.setItem('user', JSON.stringify(userData))
    setUser(userData)
  }, [])

  /**
   * Called when the user clicks logout.
   * Clears everything and redirects to login.
   */
  const logoutUser = useCallback(() => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    setUser(null)
    window.location.href = '/login'
  }, [])

  return (
    <AuthContext.Provider value={{ user, setUser, loading, loginUser, logoutUser }}>
      {children}
    </AuthContext.Provider>
  )
}
