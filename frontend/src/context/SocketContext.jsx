import { createContext, useRef, useCallback, useContext } from 'react'
import { AuthContext } from './AuthContext'

export const SocketContext = createContext(null)

export function SocketProvider({ children }) {
  /**
   * useRef instead of useState because:
   * - We don't want re-renders when the socket changes
   * - We need to access the latest value without stale closures
   * - The socket is an external resource, not UI state
   */
  const socketRef = useRef(null)
  const { user } = useContext(AuthContext)

  /**
   * Opens a WebSocket connection to a specific conversation.
   * Closes any existing connection first — only one conversation
   * is "active" at a time in this UI design.
   */
  const connectToConversation = useCallback((conversationId, handlers) => {
    // Close existing connection cleanly
    if (socketRef.current) {
      socketRef.current.close()
      socketRef.current = null
    }

    const token = localStorage.getItem('token')
    if (!token || !user) return

    const apiUrl = import.meta.env.VITE_API_URL
    const wsProtocol = apiUrl.startsWith('https') ? 'wss' : 'ws'
    const wsBase = apiUrl.replace(/^https?/, wsProtocol === 'wss' ? 'wss' : 'ws')
    const wsUrl = `${wsBase}/ws/${conversationId}?token=${token}`	
    const ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      console.log(`WebSocket connected to conversation ${conversationId}`)
      handlers.onOpen?.()
    }

    /**
     * Route incoming events to the correct handler based on type.
     * This mirrors the event system design from Module 7.
     */
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)

        switch (data.type) {
          case 'message':
            handlers.onMessage?.(data)
            break
          case 'typing_start':
            handlers.onTypingStart?.(data)
            break
          case 'typing_stop':
            handlers.onTypingStop?.(data)
            break
          case 'user_online':
            handlers.onUserOnline?.(data)
            break
          case 'user_offline':
            handlers.onUserOffline?.(data)
            break
          case 'message_read':
            handlers.onMessageRead?.(data)
            break
          default:
            console.log('Unknown WebSocket event:', data.type)
        }
      } catch (e) {
        console.error('Failed to parse WebSocket message:', e)
      }
    }

    ws.onclose = (event) => {
      console.log(`WebSocket closed (code: ${event.code})`)
      handlers.onClose?.(event)
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      handlers.onError?.(error)
    }

    socketRef.current = ws
  }, [user])

  /** Send a typed event through the active connection. */
  const sendEvent = useCallback((payload) => {
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(JSON.stringify(payload))
    }
  }, [])

  /** Send a chat message event. */
  const sendMessage = useCallback((content) => {
    sendEvent({ type: 'message', content })
  }, [sendEvent])

  /** Send typing start event. */
  const sendTypingStart = useCallback(() => {
    sendEvent({ type: 'typing_start' })
  }, [sendEvent])

  /** Send typing stop event. */
  const sendTypingStop = useCallback(() => {
    sendEvent({ type: 'typing_stop' })
  }, [sendEvent])

  /** Close the active connection manually. */
  const disconnect = useCallback(() => {
    if (socketRef.current) {
      socketRef.current.close()
      socketRef.current = null
    }
  }, [])

  return (
    <SocketContext.Provider value={{
      connectToConversation,
      sendMessage,
      sendTypingStart,
      sendTypingStop,
      disconnect,
      socketRef
    }}>
      {children}
    </SocketContext.Provider>
  )
}
