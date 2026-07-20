// src/hooks/useChat.ts — Chat state management hook

import { useState, useRef, useCallback } from 'react'
import { sendChat, clearChatSession } from '../api/client'
import type { ChatMessage } from '../types'

function newId(): string {
  return Math.random().toString(36).slice(2, 10)
}

function getOrCreateSession(): string {
  let sid = sessionStorage.getItem('field_agent_session')
  if (!sid) {
    sid = newId()
    sessionStorage.setItem('field_agent_session', sid)
  }
  return sid
}

interface UseChatReturn {
  messages: ChatMessage[]
  isLoading: boolean
  error: string | null
  sessionId: string
  sendMessage: (text: string) => Promise<void>
  clearChat: () => void
  clearError: () => void
}

export function useChat(onOrdersRefresh: () => void): UseChatReturn {
  const [messages,  setMessages]  = useState<ChatMessage[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error,     setError]     = useState<string | null>(null)
  const sessionRef = useRef<string>(getOrCreateSession())

  const clearError = useCallback(() => setError(null), [])

  // ── Clear chat ────────────────────────────────────────────────────────────
  const clearChat = useCallback(() => {
    const oldSid = sessionRef.current

    // Generate a fresh session ID immediately so the next message starts clean
    const newSid = newId()
    sessionRef.current = newSid
    sessionStorage.setItem('field_agent_session', newSid)

    // Optimistically reset UI state
    setMessages([])
    setError(null)

    // Best-effort server-side clear (fire and forget; we already reset locally)
    clearChatSession(oldSid).catch(console.error)
  }, [])

  // ── Send message ──────────────────────────────────────────────────────────
  const sendMessage = useCallback(async (text: string) => {
    const trimmed = text.trim()
    if (!trimmed || isLoading) return

    setError(null)

    const userMsg: ChatMessage = {
      id:        newId(),
      role:      'user',
      content:   trimmed,
      timestamp: Date.now(),
    }
    setMessages(prev => [...prev, userMsg])
    setIsLoading(true)

    try {
      const data = await sendChat({
        message:    trimmed,
        session_id: sessionRef.current,
      })

      // Persist the session_id returned by the server
      sessionRef.current = data.session_id
      sessionStorage.setItem('field_agent_session', data.session_id)

      const botMsg: ChatMessage = {
        id:        newId(),
        role:      'assistant',
        content:   data.reply,
        timestamp: Date.now(),
      }
      setMessages(prev => [...prev, botMsg])

      // Refresh sidebar orders (status may have changed)
      onOrdersRefresh()
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Unknown error'
      setError(msg)
      // Remove the optimistic user message on failure
      setMessages(prev => prev.filter(m => m.id !== userMsg.id))
    } finally {
      setIsLoading(false)
    }
  }, [isLoading, onOrdersRefresh])

  return {
    messages,
    isLoading,
    error,
    sessionId: sessionRef.current,
    sendMessage,
    clearChat,
    clearError,
  }
}
