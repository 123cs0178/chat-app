import { useAuth } from '../../hooks/useAuth'
import Avatar from '../common/Avatar'
import UserSearch from './UserSearch'
import ConversationItem from './ConversationItem'

export default function Sidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewConversation
}) {
  const { user, logoutUser } = useAuth()

  /**
   * Called when user clicks a search result and a conversation
   * is created or retrieved. Adds it to the list if new,
   * then activates it.
   */
  const handleConversationStart = (conversation) => {
    onNewConversation(conversation)
    onSelectConversation(conversation)
  }

  return (
    <div className="flex flex-col h-full bg-white border-r border-gray-200 w-80 flex-shrink-0">

      {/* Current user header */}
      <div className="flex items-center justify-between px-4 py-4
                      border-b border-gray-100">
        <div className="flex items-center gap-3">
          <Avatar user={user} showStatus />
          <div>
            <p className="text-sm font-semibold text-gray-800">{user?.username}</p>
            <p className="text-xs text-green-500">Online</p>
          </div>
        </div>
        <button
          onClick={logoutUser}
          title="Logout"
          className="text-gray-400 hover:text-red-500 transition-colors text-lg"
        >
          ⎋
        </button>
      </div>

      {/* Search */}
      <div className="px-4 py-3 border-b border-gray-100">
        <UserSearch onConversationStart={handleConversationStart} />
      </div>

      {/* Conversations list */}
      <div className="flex-1 overflow-y-auto">
        {conversations.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full
                          text-center px-6 text-gray-400">
            <div className="text-4xl mb-3">💬</div>
            <p className="text-sm font-medium">No conversations yet</p>
            <p className="text-xs mt-1">Search for a user above to start chatting</p>
          </div>
        ) : (
          conversations.map(convo => (
            <ConversationItem
              key={convo.id}
              conversation={convo}
              isActive={convo.id === activeConversationId}
              onClick={() => onSelectConversation(convo)}
            />
          ))
        )}
      </div>
    </div>
  )
}
