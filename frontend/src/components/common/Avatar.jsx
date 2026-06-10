/**
 * Displays a user avatar.
 * Falls back to the first letter of the username if no image URL.
 * Shows a green dot for online status when showStatus is true.
 */
export default function Avatar({ user, size = 'md', showStatus = false }) {
  const sizes = {
    sm: 'w-8 h-8 text-xs',
    md: 'w-10 h-10 text-sm',
    lg: 'w-12 h-12 text-base',
  }

  return (
    <div className="relative inline-block">
      {user?.avatar_url ? (
        <img
          src={user.avatar_url}
          alt={user.username}
          className={`${sizes[size]} rounded-full object-cover`}
        />
      ) : (
        <div className={`
          ${sizes[size]} rounded-full bg-blue-500
          flex items-center justify-center
          text-white font-semibold uppercase
        `}>
          {user?.username?.[0] ?? '?'}
        </div>
      )}

      {showStatus && (
        <span className={`
          absolute bottom-0 right-0
          w-2.5 h-2.5 rounded-full border-2 border-white
          ${user?.is_online ? 'bg-green-500' : 'bg-gray-400'}
        `} />
      )}
    </div>
  )
}
