import Avatar from '../common/Avatar'
import { formatMessageTime } from '../../utils/formatTime'

export default function ConversationItem({ conversation, isActive, onClick }) {
  const { other_user, last_message } = conversation

  return (
    <button
      onClick={onClick}
      className={`
        w-full flex items-center gap-3 px-4 py-3
        hover:bg-gray-100 transition-colors text-left
        ${isActive ? 'bg-blue-50 border-r-2 border-blue-500' : ''}
      `}
    >
      <Avatar user={other_user} showStatus />

      <div className="flex-1 min-w-0">
        <div className="flex items-center justify-between">
          <p className="text-sm font-semibold text-gray-800 truncate">
            {other_user.username}
          </p>
          {last_message && (
            <span className="text-xs text-gray-400 flex-shrink-0 ml-2">
              {formatMessageTime(last_message.created_at)}
            </span>
          )}
        </div>
        <p className="text-xs text-gray-500 truncate mt-0.5">
          {last_message
            ? last_message.content
            : 'No messages yet'}
        </p>
      </div>
    </button>
  )
}
