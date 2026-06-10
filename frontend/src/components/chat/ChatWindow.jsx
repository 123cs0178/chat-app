import { useState, useEffect, useRef, useCallback } from 'react'
import { useAuth } from '../../hooks/useAuth'
import { useSocket } from '../../hooks/useSocket'
import { getMessages } from '../../api/messageApi'
import ChatHeader from './ChatHeader'
import MessageBubble from './MessageBubble'
import TypingIndicator from './TypingIndicator'
import MessageInput from './MessageInput'
import Spinner from '../common/Spinner'

export default function ChatWindow({ conversation }) {
  const { user } = useAuth()
  const { connectToConversation, disconnect } = useSocket()

  const [messages, setMessages] = useState([])
  const [hasMore, setHasMore] = useState(false)
  const [nextCursor, setNextCursor] = useState(null)
  const [loadingHistory, setLoadingHistory] = useState(false)
  const [loadingMore, setLoadingMore] = useState(false)
  const [typingUser, setTypingUser] = useState(null)
  const [otherUser, setOtherUser] = useState(conversation?.other_user)

  const bottomRef = useRef(null)        // Scroll anchor at bottom
  const topRef = useRef(null)           // Scroll anchor at top (load more)
  const isFirstLoad = useRef(true)

  /**
   * Load message history for the active conversation.
   * On first load, scrolls to the bottom.
   * On "load more", preserves scroll position.
   */
  const loadMessages = useCallback(async (cursor = null) => {
    if (!conversation) return

    cursor ? setLoadingMore(true) : setLoadingHistory(true)

    try {
      const params = { limit: 50 }
      if (cursor) params.before = cursor

      const res = await getMessages(conversation.id, params)
      const { messages: fetched, has_more, next_cursor } = res.data

      setMessages(prev =>
        cursor ? [...fetched, ...prev] : fetched
      )
      setHasMore(has_more)
      setNextCursor(next_cursor)

    } catch (err) {
      console.error('Failed to load messages:', err)
    } finally {
      setLoadingHistory(false)
      setLoadingMore(false)
    }
  }, [conversation])

  /**
   * When the active conversation changes:
   * 1. Reset all state
   * 2. Load message history
   * 3. Connect WebSocket
   */
  useEffect(() => {
    if (!conversation) return

    // Reset state for new conversation
    setMessages([])
    setHasMore(false)
    setNextCursor(null)
    setTypingUser(null)
    setOtherUser(conversation.other_user)
    isFirstLoad.current = true

    loadMessages()

    // Connect WebSocket with event handlers
    connectToConversation(conversation.id, {
      onOpen: () => console.log('Chat connected'),

      onMessage: (data) => {
        setMessages(prev => [...prev, data])
        // Scroll to bottom when new message arrives
        setTimeout(() => {
          bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
        }, 50)
      },

      onTypingStart: (data) => {
        // Only show typing indicator for the other user
        if (data.user_id !== user?.id) {
          setTypingUser(data.username)
        }
      },

      onTypingStop: (data) => {
        if (data.user_id !== user?.id) {
          setTypingUser(null)
        }
      },

      onUserOnline: (data) => {
        if (data.user_id === conversation.other_user.id) {
          setOtherUser(prev => ({
            ...prev,
            is_online: true
          }))
        }
      },

      onUserOffline: (data) => {
        if (data.user_id === conversation.other_user.id) {
          setOtherUser(prev => ({
            ...prev,
            is_online: false,
            last_seen: new Date().toISOString()
          }))
        }
      },		 	

      onMessageRead: (data) => {
        setMessages(prev =>
          prev.map(msg =>
            msg.id === data.message_id ? { ...msg, is_read: true } : msg
          )
        )
      },
    })

    return () => disconnect()
  }, [conversation?.id])  // Only re-run when conversation ID changes

  /**
   * Scroll to bottom after initial message load.
   */
  useEffect(() => {
    if (!loadingHistory && isFirstLoad.current && messages.length > 0) {
      bottomRef.current?.scrollIntoView({ behavior: 'instant' })
      isFirstLoad.current = false
    }
  }, [loadingHistory, messages.length])

  // No conversation selected — show empty state
  if (!conversation) {
    return (
      <div className="flex-1 flex items-center justify-center
                      bg-gray-50 text-center">
        <div>
          <div className="text-6xl mb-4">💬</div>
          <h2 className="text-xl font-semibold text-gray-700">
            Select a conversation
          </h2>
          <p className="text-gray-400 text-sm mt-2">
            Choose from the list or search for a user to start chatting
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 flex flex-col h-full overflow-hidden">

      <ChatHeader otherUser={otherUser} />

      {/* Message history */}
      <div className="flex-1 overflow-y-auto px-4 py-4 space-y-1 bg-gray-50">

        {/* Load more button */}
        {hasMore && (
          <div className="flex justify-center py-2" ref={topRef}>
            <button
              onClick={() => loadMessages(nextCursor)}
              disabled={loadingMore}
              className="text-sm text-blue-600 hover:underline
                         disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loadingMore ? 'Loading...' : 'Load earlier messages'}
            </button>
          </div>
        )}

        {/* Initial load spinner */}
        {loadingHistory ? (
          <div className="flex justify-center py-12">
            <Spinner />
          </div>
        ) : (
          <>
            {messages.length === 0 && (
              <div className="flex justify-center py-12">
                <p className="text-sm text-gray-400">
                  No messages yet. Say hello! 👋
                </p>
              </div>
            )}
            {messages.map((message, index) => {
              const prevMessage = messages[index - 1]
              // Show avatar only when the sender changes
              const showAvatar =
                !prevMessage || prevMessage.sender_id !== message.sender_id
              return (
                <MessageBubble
                  key={message.id}
                  message={message}
                  showAvatar={showAvatar}
                />
              )
            })}
          </>
        )}

        {/* Typing indicator */}
        {typingUser && <TypingIndicator username={typingUser} />}

        {/* Invisible div at the bottom — scroll target */}
        <div ref={bottomRef} />
      </div>

      <MessageInput disabled={loadingHistory} />
    </div>
  )
}
