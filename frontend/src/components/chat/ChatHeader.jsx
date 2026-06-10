import Avatar from '../common/Avatar'
import { formatLastSeen } from '../../utils/formatTime'

export default function ChatHeader({ otherUser }) {
  if (!otherUser) return (
    <div className="h-16 border-b border-gray-100 bg-white" />
  )

  return (
    <div className="flex items-center gap-3 px-4 py-3
                    bg-white border-b border-gray-100 h-16">
      <Avatar user={otherUser} showStatus />
      <div>
        <p className="text-sm font-semibold text-gray-800">
          {otherUser.username}
        </p>
        <p className="text-xs text-gray-500">
          {otherUser.is_online
            ? 'Online'
            : formatLastSeen(otherUser.last_seen)}
        </p>
      </div>
    </div>
  )
}
