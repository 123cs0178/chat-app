/**
 * Formats a timestamp for display in the chat UI.
 *
 * Today's messages    → "2:45 PM"
 * This week           → "Mon 2:45 PM"
 * Older               → "Jan 15"
 */
export function formatMessageTime(timestamp) {
  if (!timestamp) return ''

  const date = new Date(timestamp)
  const now = new Date()

  const isToday = date.toDateString() === now.toDateString()

  const startOfWeek = new Date(now)
  startOfWeek.setDate(now.getDate() - now.getDay())
  const isThisWeek = date >= startOfWeek

  if (isToday) {
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  if (isThisWeek) {
    return date.toLocaleDateString([], { weekday: 'short' }) +
      ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  }

  return date.toLocaleDateString([], { month: 'short', day: 'numeric' })
}

/**
 * Formats last seen timestamp.
 * "last seen today at 2:45 PM"
 * "last seen Monday at 10:30 AM"
 */
export function formatLastSeen(timestamp) {
  if (!timestamp) return 'last seen a long time ago'

  const date = new Date(timestamp)
  const now = new Date()
  const isToday = date.toDateString() === now.toDateString()

  const time = date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })

  if (isToday) return `last seen today at ${time}`

  const day = date.toLocaleDateString([], { weekday: 'long' })
  return `last seen ${day} at ${time}`
}
