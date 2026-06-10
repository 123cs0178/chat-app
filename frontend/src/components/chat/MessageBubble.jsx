import { useAuth } from '../../hooks/useAuth'
import Avatar from '../common/Avatar'
import { formatMessageTime } from '../../utils/formatTime'

export default function MessageBubble({ message, showAvatar }) {
  const { user } = useAuth()
  const isMine = message.sender_id === user?.id

  return (
    <div className={`flex items-end gap-2 ${isMine ? 'flex-row-reverse' : 'flex-row'}`}>

      {/* Avatar — only shown for the other user */}
      <div className="w-8 flex-shrink-0">
        {!isMine && showAvatar && (
          <Avatar user={message.sender} size="sm" />
        )}
      </div>

      <div className={`
        max-w-xs lg:max-w-md xl:max-w-lg
        ${isMine ? 'items-end' : 'items-start'}
        flex flex-col gap-1
      `}>
        <div className={`
          px-4 py-2.5 rounded-2xl text-sm leading-relaxed
          ${isMine
            ? 'bg-blue-600 text-white rounded-br-sm'
            : 'bg-gray-100 text-gray-800 rounded-bl-sm'
          }
        `}>
          {message.content}
        </div>

        <div className="flex items-center gap-1 px-1">
          <span className="text-xs text-gray-400">
            {formatMessageTime(message.created_at)}
          </span>
          {/* Read receipt — only shown on sender's own messages */}
          {isMine && (
            <span className={`text-xs ${message.is_read ? 'text-blue-500' : 'text-gray-400'}`}>
              {message.is_read ? '✓✓' : '✓'}
            </span>
          )}
        </div>
      </div>
    </div>
  )
}
