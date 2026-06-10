import { useState, useEffect } from 'react'
import { getConversations } from '../api/conversationApi'
import Sidebar from '../components/sidebar/Sidebar'
import ChatWindow from '../components/chat/ChatWindow'

export default function ChatPage() {
  const [conversations, setConversations] = useState([])
  const [activeConversation, setActiveConversation] = useState(null)

  /**
   * Load all conversations when the page mounts.
   */
  useEffect(() => {
    const load = async () => {
      try {
        const res = await getConversations()
        setConversations(res.data)
      } catch (err) {
        console.error('Failed to load conversations:', err)
      }
    }
    load()
  }, [])

  /**
   * Called when user clicks a conversation in the sidebar.
   * Sets it as active so ChatWindow renders it.
   */
  const handleSelectConversation = (conversation) => {
    setActiveConversation(conversation)
  }

  /**
   * Called when a new conversation is created via user search.
   * Adds it to the top of the list if it doesn't already exist.
   */
  const handleNewConversation = (conversation) => {
    setConversations(prev => {
      const exists = prev.find(c => c.id === conversation.id)
      if (exists) return prev
      return [conversation, ...prev]
    })
  }

  /**
   * When a new message arrives via WebSocket, update the
   * last_message preview in the conversation list.
   */
  const handleMessageSent = (conversationId, message) => {
    setConversations(prev =>
      prev.map(c =>
        c.id === conversationId
          ? { ...c, last_message: message }
          : c
      )
    )
  }

  return (
    <div className="flex h-screen overflow-hidden bg-gray-50">
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversation?.id}
        onSelectConversation={handleSelectConversation}
        onNewConversation={handleNewConversation}
      />
      <ChatWindow
        conversation={activeConversation}
        onMessageSent={handleMessageSent}
      />
    </div>
  )
}
