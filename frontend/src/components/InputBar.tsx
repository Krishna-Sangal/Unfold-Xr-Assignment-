// src/components/InputBar.tsx

import React, { useRef, useEffect, KeyboardEvent } from 'react'

interface Props {
  value: string
  onChange: (v: string) => void
  onSend: () => void
  isLoading: boolean
  error: string | null
  onClearError: () => void
}

export const InputBar: React.FC<Props> = ({
  value, onChange, onSend, isLoading, error, onClearError,
}) => {
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Auto-grow textarea height
  useEffect(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 140)}px`
  }, [value])

  const handleKey = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      onSend()
    }
  }

  const canSend = value.trim().length > 0 && !isLoading

  return (
    <div className="input-area">
      {error && (
        <div className="error-banner" role="alert" aria-live="assertive">
          <span aria-hidden="true">⚠️</span>
          <span className="error-banner__text">{error}</span>
          <button
            id="dismiss-error-btn"
            className="error-banner__dismiss"
            onClick={onClearError}
            aria-label="Dismiss error"
          >
            ✕
          </button>
        </div>
      )}

      <div className={`input-row ${isLoading ? 'input-row--loading' : ''}`}>
        <textarea
          id="message-input"
          ref={textareaRef}
          className="message-input"
          placeholder="Ask about your work orders or maintenance procedures…"
          value={value}
          onChange={e => onChange(e.target.value)}
          onKeyDown={handleKey}
          rows={1}
          disabled={isLoading}
          aria-label="Message input"
          aria-multiline="true"
          aria-disabled={isLoading}
        />
        <button
          id="send-button"
          className="send-button"
          onClick={onSend}
          disabled={!canSend}
          aria-label="Send message"
          title="Send (Enter)"
        >
          {isLoading ? (
            <span className="spinner" aria-hidden="true" />
          ) : (
            <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
            </svg>
          )}
        </button>
      </div>

      <p className="input-hint">
        <kbd>Enter</kbd> to send · <kbd>Shift+Enter</kbd> for new line
      </p>
    </div>
  )
}
