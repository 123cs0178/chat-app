import { useState, useCallback } from 'react'
import { searchUsers } from '../../api/userApi'
import { startConversation } from '../../api/conversationApi'
import Avatar from '../common/Avatar'

/**
 * onConversationStart: called when a search result is clicked,
 * passes the new/existing conversation to the parent.
 */
export default function UserSearch({ onConversationStart }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [starting, setStarting] = useState(null)  // userId being started

  const handleSearch = useCallback(async (e) => {
    const value = e.target.value
    setQuery(value)

    if (!value.trim()) {
      setResults([])
      return
    }

    setLoading(true)
    try {
      const res = await searchUsers(value)
      setResults(res.data)
    } catch {
      setResults([])
    } finally {
      setLoading(false)
    }
  }, [])

  const handleStartConversation = async (user) => {
    setStarting(user.id)
    try {
      const res = await startConversation(user.id)
      onConversationStart(res.data)
      // Clear search after starting conversation
      setQuery('')
      setResults([])
    } catch (err) {
      console.error('Failed to start conversation:', err)
    } finally {
      setStarting(null)
    }
  }

  return (
    <div className="relative">
      <div className="relative">
        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm">
          🔍
        </span>
        <input
          type="text"
          value={query}
          onChange={handleSearch}
          placeholder="Search users..."
          className="w-full pl-9 pr-4 py-2 bg-gray-100 rounded-lg text-sm
                     focus:outline-none focus:ring-2 focus:ring-blue-500
                     focus:bg-white transition-colors"
        />
        {query && (
          <button
            onClick={() => { setQuery(''); setResults([]) }}
            className="absolute right-3 top-1/2 -translate-y-1/2
                       text-gray-400 hover:text-gray-600 text-sm"
          >
            ✕
          </button>
        )}
      </div>

      {/* Search results dropdown */}
      {(results.length > 0 || (loading && query)) && (
        <div className="absolute top-full left-0 right-0 mt-1 bg-white
                        rounded-lg shadow-lg border border-gray-100 z-10
                        max-h-64 overflow-y-auto">
          {loading && (
            <div className="px-4 py-3 text-sm text-gray-400">Searching...</div>
          )}
          {results.map(user => (
            <button
              key={user.id}
              onClick={() => handleStartConversation(user)}
              disabled={starting === user.id}
              className="w-full flex items-center gap-3 px-4 py-3
                         hover:bg-gray-50 transition-colors text-left
                         disabled:opacity-60"
            >
              <Avatar user={user} size="sm" showStatus />
              <div>
                <p className="text-sm font-medium text-gray-800">
                  {user.username}
                </p>
                <p className="text-xs text-gray-400">
                  {user.is_online ? 'Online' : 'Offline'}
                </p>
              </div>
              {starting === user.id && (
                <span className="ml-auto text-xs text-gray-400">Opening...</span>
              )}
            </button>
          ))}
          {!loading && results.length === 0 && query && (
            <div className="px-4 py-3 text-sm text-gray-400">
              No users found for "{query}"
            </div>
          )}
        </div>
      )}
    </div>
  )
}
