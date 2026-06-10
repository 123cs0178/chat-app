import { useContext } from 'react'
import { AuthContext } from '../context/AuthContext'

/**
 * Convenience hook — instead of importing both useContext
 * and AuthContext everywhere, components just call useAuth().
 */
export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return context
}
