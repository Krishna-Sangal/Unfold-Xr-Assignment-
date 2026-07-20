// src/App.tsx

import { useState, useCallback, useEffect } from 'react'
import { Sidebar } from './components/Sidebar'
import { ChatWindow } from './components/ChatWindow'
import { InputBar } from './components/InputBar'
import { useChat } from './hooks/useChat'
import { fetchMe, fetchMyWorkOrders } from './api/client'
import type { User, WorkOrder } from './types'

export default function App() {
  const [inputValue,    setInputValue]    = useState('')
  const [user,          setUser]          = useState<User | null>(null)
  const [orders,        setOrders]        = useState<WorkOrder[]>([])
  const [ordersLoading, setOrdersLoading] = useState(true)

  const refreshOrders = useCallback(() => {
    fetchMyWorkOrders()
      .then(setOrders)
      .catch(console.error)
  }, [])

  const { messages, isLoading, error, sendMessage, clearChat, clearError } = useChat(refreshOrders)

  // Initial data load
  useEffect(() => {
    fetchMe().then(setUser).catch(console.error)
    fetchMyWorkOrders()
      .then(setOrders)
      .catch(console.error)
      .finally(() => setOrdersLoading(false))
  }, [])

  const handleSend = useCallback(() => {
    if (!inputValue.trim()) return
    sendMessage(inputValue)
    setInputValue('')
  }, [inputValue, sendMessage])

  const handleQuick = useCallback((text: string) => {
    sendMessage(text)
  }, [sendMessage])

  const handleOrderClick = useCallback((wo: WorkOrder) => {
    sendMessage(`Tell me about work order ${wo.id}`)
  }, [sendMessage])

  const handleNewChat = useCallback(() => {
    clearChat()
    refreshOrders()
  }, [clearChat, refreshOrders])

  return (
    <div className="app">
      <Sidebar
        user={user}
        orders={orders}
        loading={ordersLoading}
        onOrderClick={handleOrderClick}
      />

      <main className="main" id="main-content">
        {/* Header */}
        <header className="app-header">
          <div className="app-header__icon" aria-hidden="true">🤖</div>
          <div className="app-header__text">
            <h1 className="app-header__title">Field Service Assistant</h1>
            <p className="app-header__sub">Knowledge-grounded · Tool-calling · Context-aware</p>
          </div>

          {/* New Chat button — only visible when a conversation is in progress */}
          {messages.length > 0 && (
            <button
              id="new-chat-btn"
              className="new-chat-btn"
              onClick={handleNewChat}
              disabled={isLoading}
              aria-label="Start a new conversation"
              title="New Chat"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor" width="14" height="14">
                <path d="M19 13H13V19H11V13H5V11H11V5H13V11H19V13Z"/>
              </svg>
              New Chat
            </button>
          )}

          <div className="app-header__status" aria-label="AI status: active">
            <span className="status-dot" aria-hidden="true" />
            AI Active
          </div>
        </header>

        <ChatWindow
          messages={messages}
          isLoading={isLoading}
          onQuickPrompt={messages.length === 0 ? handleQuick : undefined}
        />

        <InputBar
          value={inputValue}
          onChange={setInputValue}
          onSend={handleSend}
          isLoading={isLoading}
          error={error}
          onClearError={clearError}
        />
      </main>
    </div>
  )
}
