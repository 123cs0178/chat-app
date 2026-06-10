import { useState, useRef, useCallback } from 'react'
import { useSocket } from '../../hooks/useSocket'

/**
 * Handles message typing and sending.
 *
 * Typing indicator logic:
 * - Send typing_start on first keypress (not on every keypress)
 * - Send typing_stop 1.5s after the user stops typing
 * - Uses a ref for the timeout to avoid stale closure issues
 */
export default function MessageInput({ disabled }) {
  const { sendMessage, sendTypingStart, sendTypingStop } = useSocket()
  const [content, setContent] = useState('')
  const isTypingRef = useRef(false)
  const typingTimeoutRef = useRef(null)

  const handleStopTyping = useCallback(() => {
    if (isTypingRef.current) {
      isTypingRef.current = false
      sendTypingStop()
    }
  }, [sendTypingStop])

  const handleChange = useCallback((e) => {
    setContent(e.target.value)

    // First keypress — send typing_start
    if (!isTypingRef.current) {
      isTypingRef.current = true
      sendTypingStart()
    }

    // Reset the stop timer on every keypress
    clearTimeout(typingTimeoutRef.current)
    typingTimeoutRef.current = setTimeout(handleStopTyping, 1500)
  }, [sendTypingStart, handleStopTyping])

  const handleSend = useCallback(() => {
    const trimmed = content.trim()
    if (!trimmed || disabled) return

    sendMessage(trimmed)
    setContent('')

    // Clear typing state immediately on send
    clearTimeout(typingTimeoutRef.current)
    handleStopTyping()
  }, [content, disabled, sendMessage, handleStopTyping])

  const handleKeyDown = useCallback((e) => {
    // Send on Enter, new line on Shift+Enter
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }, [handleSend])

  return (
    <div className="flex items-end gap-3 px-4 py-4 bg-white border-t border-gray-100">
      <textarea
        value={content}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        disabled={disabled}
        placeholder={disabled ? 'Select a conversation to start chatting' : 'Type a message...'}
        rows={1}
        className="flex-1 resize-none px-4 py-2.5 bg-gray-100 rounded-2xl
                   text-sm focus:outline-none focus:ring-2 focus:ring-blue-500
                   focus:bg-white transition-colors max-h-32 disabled:opacity-50
                   disabled:cursor-not-allowed"
        style={{ minHeight: '42px' }}
      />
      <button
        onClick={handleSend}
        disabled={!content.trim() || disabled}
        className="w-10 h-10 bg-blue-600 text-white rounded-full
                   flex items-center justify-center flex-shrink-0
                   hover:bg-blue-700 disabled:opacity-40
                   disabled:cursor-not-allowed transition-colors"
      >
        <span className="text-lg leading-none ml-0.5">➤</span>
      </button>
    </div>
  )
}
