// src/api/client.ts — Typed API client

import type { ChatRequest, ChatResponse, User, WorkOrder } from '../types'

const BASE = '' // proxied by Vite to http://localhost:8000

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }))
    throw new Error(err.detail ?? `HTTP error ${res.status}`)
  }
  return res.json() as Promise<T>
}

export async function sendChat(payload: ChatRequest): Promise<ChatResponse> {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  return handleResponse<ChatResponse>(res)
}

export async function clearChatSession(sessionId: string): Promise<void> {
  await fetch(`${BASE}/chat/${encodeURIComponent(sessionId)}`, {
    method: 'DELETE',
  })
  // We ignore failures here: even if the server-side clear fails,
  // the frontend resets its own state and issues a fresh session_id.
}

export async function fetchMe(): Promise<User> {
  const res = await fetch(`${BASE}/me`)
  return handleResponse<User>(res)
}

export async function fetchMyWorkOrders(): Promise<WorkOrder[]> {
  const res = await fetch(`${BASE}/work-orders`)
  return handleResponse<WorkOrder[]>(res)
}

export async function fetchWorkOrder(id: string): Promise<WorkOrder> {
  const res = await fetch(`${BASE}/work-orders/${id}`)
  return handleResponse<WorkOrder>(res)
}

