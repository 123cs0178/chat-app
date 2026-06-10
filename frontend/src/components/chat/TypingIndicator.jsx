/**
 * Animated "..." bubble shown when the other user is typing.
 * The three dots animate in sequence using Tailwind's
 * animate-bounce with staggered delays.
 */
export default function TypingIndicator({ username }) {
  return (
    <div className="flex items-end gap-2 px-4">
      <div className="bg-gray-100 rounded-2xl rounded-bl-sm px-4 py-3">
        <div className="flex items-center gap-1">
          {[0, 150, 300].map((delay) => (
            <div
              key={delay}
              className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
              style={{ animationDelay: `${delay}ms` }}
            />
          ))}
        </div>
      </div>
      <span className="text-xs text-gray-400 mb-1">{username} is typing</span>
    </div>
  )
}
