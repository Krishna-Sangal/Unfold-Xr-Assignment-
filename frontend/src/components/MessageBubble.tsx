// src/components/MessageBubble.tsx

import React from 'react'
import type { ChatMessage } from '../types'

interface Props {
  message: ChatMessage
}

function formatTime(ts: number): string {
  return new Date(ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

/**
 * renderInline — renders bold (**text**) and inline code (`text`) within a
 * single line of text. Returns an array of React nodes.
 */
function renderInline(text: string, keyPrefix: string): React.ReactNode[] {
  const nodes: React.ReactNode[] = []
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)
  parts.forEach((part, i) => {
    const key = `${keyPrefix}-inline-${i}`
    if (part.startsWith('**') && part.endsWith('**')) {
      nodes.push(<strong key={key}>{part.slice(2, -2)}</strong>)
    } else if (part.startsWith('`') && part.endsWith('`')) {
      nodes.push(<code key={key} className="inline-code">{part.slice(1, -1)}</code>)
    } else {
      nodes.push(<React.Fragment key={key}>{part}</React.Fragment>)
    }
  })
  return nodes
}

/**
 * renderContent — full markdown-lite renderer.
 *
 * Supported syntax:
 *   ## Heading       → <h3> (styled as section header)
 *   - item / * item  → <ul><li>
 *   1. item          → <ol><li>
 *   **bold**         → <strong>
 *   `code`           → <code>
 *   blank line       → paragraph break
 */
function renderContent(text: string): React.ReactNode {
  // Split into logical blocks separated by blank lines
  const lines = text.split('\n')
  const blocks: React.ReactNode[] = []
  let i = 0
  let blockKey = 0

  while (i < lines.length) {
    const line = lines[i]

    // ── Heading: ## text ────────────────────────────────────────────────────
    if (/^#{1,3}\s+/.test(line)) {
      const headingText = line.replace(/^#{1,3}\s+/, '')
      blocks.push(
        <p key={blockKey++} className="md-heading">
          {renderInline(headingText, String(blockKey))}
        </p>
      )
      i++
      continue
    }

    // ── Bullet list: lines starting with - or * ─────────────────────────────
    if (/^[-*]\s+/.test(line)) {
      const items: React.ReactNode[] = []
      while (i < lines.length && /^[-*]\s+/.test(lines[i])) {
        const itemText = lines[i].replace(/^[-*]\s+/, '')
        items.push(
          <li key={i}>{renderInline(itemText, `li-${i}`)}</li>
        )
        i++
      }
      blocks.push(<ul key={blockKey++} className="md-list">{items}</ul>)
      continue
    }

    // ── Numbered list: lines starting with 1. 2. etc. ──────────────────────
    if (/^\d+\.\s+/.test(line)) {
      const items: React.ReactNode[] = []
      while (i < lines.length && /^\d+\.\s+/.test(lines[i])) {
        const itemText = lines[i].replace(/^\d+\.\s+/, '')
        items.push(
          <li key={i}>{renderInline(itemText, `oli-${i}`)}</li>
        )
        i++
      }
      blocks.push(<ol key={blockKey++} className="md-list md-list--ordered">{items}</ol>)
      continue
    }

    // ── Horizontal rule ────────────────────────────────────────────────────
    if (/^---+$/.test(line.trim())) {
      blocks.push(<hr key={blockKey++} className="md-hr" />)
      i++
      continue
    }

    // ── Blank line: skip ────────────────────────────────────────────────────
    if (line.trim() === '') {
      i++
      continue
    }

    // ── Paragraph: collect consecutive non-blank, non-special lines ─────────
    const paraLines: string[] = []
    while (
      i < lines.length &&
      lines[i].trim() !== '' &&
      !/^#{1,3}\s+/.test(lines[i]) &&
      !/^[-*]\s+/.test(lines[i]) &&
      !/^\d+\.\s+/.test(lines[i]) &&
      !/^---+$/.test(lines[i].trim())
    ) {
      paraLines.push(lines[i])
      i++
    }

    if (paraLines.length > 0) {
      const paraNodes: React.ReactNode[] = []
      paraLines.forEach((pLine, j) => {
        if (j > 0) paraNodes.push(<br key={`br-${blockKey}-${j}`} />)
        paraNodes.push(...renderInline(pLine, `para-${blockKey}-${j}`))
      })
      blocks.push(<p key={blockKey++} className="md-para">{paraNodes}</p>)
    }
  }

  return <>{blocks}</>
}

export const MessageBubble: React.FC<Props> = ({ message }) => {
  const isUser = message.role === 'user'

  return (
    <div
      className={`message-row ${isUser ? 'message-row--user' : 'message-row--assistant'}`}
      role="listitem"
    >
      <div className={`avatar ${isUser ? 'avatar--user' : 'avatar--bot'}`} aria-hidden="true">
        {isUser ? 'RK' : '🤖'}
      </div>
      <div className="message-content">
        <div className={`bubble ${isUser ? 'bubble--user' : 'bubble--assistant'}`}>
          {isUser
            ? renderInline(message.content, 'user')
            : renderContent(message.content)
          }
        </div>
        <time className="message-time" dateTime={new Date(message.timestamp).toISOString()}>
          {formatTime(message.timestamp)}
        </time>
      </div>
    </div>
  )
}
