// src/components/ChatWindow.tsx

import React, { useEffect, useRef } from 'react'
import { MessageBubble } from './MessageBubble'
import type { ChatMessage } from '../types'

interface ChatWindowProps {
  messages: ChatMessage[]
  isLoading: boolean
  onQuickPrompt?: (text: string) => void
}

const QUICK_PROMPTS = [
  { icon: '📋', text: 'List my work orders' },
  { icon: '🔄', text: 'How do I reset a CU-series cooling unit?' },
  { icon: '🔒', text: 'Explain the lockout/tagout procedure' },
  { icon: '⚠️', text: 'When should I escalate a work order?' },
  { icon: '🛡️', text: 'What are the warranty rules?' },
  { icon: '🌀', text: 'How often should I replace air filters?' },
]

export const ChatWindow: React.FC<ChatWindowProps> = ({ messages, isLoading, onQuickPrompt }) => {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const isEmpty = messages.length === 0

  return (
    <section className="chat-window" aria-label="Chat messages" role="log">
      {isEmpty && !isLoading ? (
        <div className="welcome" aria-label="Welcome screen">
          <div className="welcome__icon" aria-hidden="true">🛠️</div>
          <h2 className="welcome__title">Field Service Assistant</h2>
          <p className="welcome__sub">
            Ask me about your work orders, maintenance procedures,
            safety rules, or warranty policies. I can also update
            statuses, add notes, and escalate issues.
          </p>
          {onQuickPrompt && (
            <div className="quick-grid" role="list" aria-label="Quick prompts">
              {QUICK_PROMPTS.map((q, i) => (
                <button
                  key={i}
                  id={`quick-prompt-${i}`}
                  className="quick-chip"
                  onClick={() => onQuickPrompt(q.text)}
                  role="listitem"
                  aria-label={`Quick prompt: ${q.text}`}
                >
                  <span aria-hidden="true">{q.icon}</span>
                  {q.text}
                </button>
              ))}
            </div>
          )}
        </div>
      ) : (
        <div className="messages-list" role="list" aria-label="Message history">
          {messages.map(msg => (
            <MessageBubble key={msg.id} message={msg} />
          ))}
          {isLoading && (
            <div className="message-row message-row--assistant" aria-live="polite" aria-label="Assistant is typing">
              <div className="avatar avatar--bot" aria-hidden="true">🤖</div>
              <div className="typing-indicator" aria-hidden="true">
                <span className="typing-dot" />
                <span className="typing-dot" />
                <span className="typing-dot" />
              </div>
            </div>
          )}
        </div>
      )}
      <div ref={bottomRef} />
    </section>
  )
}
