import { useAuth } from '../hooks/useAuth'

export default function ChatPage() {
  const { user, logoutUser } = useAuth()

  return (
    <div className="flex items-center justify-center h-screen bg-gray-100">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-gray-800 mb-2">
          Welcome, {user?.username}!
        </h1>
        <p className="text-gray-500 mb-4">Chat UI coming in Module 9</p>
        <button
          onClick={logoutUser}
          className="px-4 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600"
        >
          Logout
        </button>
      </div>
    </div>
  )
}
