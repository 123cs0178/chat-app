import { Navigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'

/**
 * Wraps routes that require authentication.
 *
 * While session is being restored (loading = true):
 *   → Show nothing (prevents flash of login page)
 *
 * If no user after loading:
 *   → Redirect to /login
 *
 * If user exists:
 *   → Render the protected content
 *
 * Usage in App.jsx:
 *   <Route path="/chat" element={<ProtectedRoute><ChatPage /></ProtectedRoute>} />
 */
export default function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (!user) {
    return <Navigate to="/login" replace />
  }

  return children
}
