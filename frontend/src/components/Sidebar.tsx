// src/components/Sidebar.tsx

import React from 'react'
import type { User, WorkOrder, WorkOrderStatus } from '../types'

interface Props {
  user: User | null
  orders: WorkOrder[]
  loading: boolean
  onOrderClick: (wo: WorkOrder) => void
}

const STATUS_LABELS: Record<WorkOrderStatus, { label: string; cls: string }> = {
  'Open':        { label: 'Open',        cls: 'badge--open' },
  'In Progress': { label: 'In Progress', cls: 'badge--progress' },
  'On Hold':     { label: 'On Hold',     cls: 'badge--hold' },
  'Completed':   { label: 'Completed',   cls: 'badge--done' },
}

function dueLabel(dateStr: string): string {
  const diff = Math.ceil(
    (new Date(dateStr).getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  )
  if (diff < 0)  return `${Math.abs(diff)}d overdue`
  if (diff === 0) return 'Due today'
  return `${diff}d left`
}

export const Sidebar: React.FC<Props> = ({ user, orders, loading, onOrderClick }) => {
  const initials = user
    ? user.name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
    : '?'

  return (
    <aside className="sidebar" aria-label="Sidebar navigation">
      {/* Logo */}
      <div className="sidebar__header">
        <div className="logo">
          <div className="logo__icon" aria-hidden="true">🛠</div>
          <div>
            <div className="logo__name">UnfoldXR</div>
            <div className="logo__sub">Field Assistant</div>
          </div>
        </div>

        {/* User card */}
        {user && (
          <div className="user-card" aria-label="Logged-in technician">
            <div className="user-card__avatar" aria-hidden="true">{initials}</div>
            <div className="user-card__info">
              <div className="user-card__name">{user.name}</div>
              <div className="user-card__role">{user.role}</div>
            </div>
            <div className="online-dot" title="Online" aria-label="Online status: active" />
          </div>
        )}
      </div>

      {/* Orders list */}
      <nav className="sidebar__orders" aria-label="Your work orders">
        <h2 className="sidebar__orders-title">My Work Orders</h2>

        {loading && <p className="sidebar__loading">Loading…</p>}

        {!loading && orders.length === 0 && (
          <p className="sidebar__empty">No orders assigned.</p>
        )}

        {!loading && orders.map(wo => {
          const badge = STATUS_LABELS[wo.status] ?? { label: wo.status, cls: '' }
          return (
            <button
              key={wo.id}
              id={`order-card-${wo.id}`}
              className="order-card"
              onClick={() => onOrderClick(wo)}
              aria-label={`Work order ${wo.id}: ${wo.title}, status ${wo.status}`}
            >
              {wo.escalated && (
                <span className="escalated-flag" aria-label="Escalated" title="Escalated">🚨</span>
              )}
              <div className="order-card__id">{wo.id}</div>
              <div className="order-card__title">{wo.title}</div>
              <div className="order-card__meta">
                <span className={`badge ${badge.cls}`}>{badge.label}</span>
                <span className="order-card__due">{dueLabel(wo.dueDate)}</span>
              </div>
            </button>
          )
        })}
      </nav>
    </aside>
  )
}
