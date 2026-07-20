// src/types/index.ts — Shared TypeScript types (mirrors backend schemas)

export type WorkOrderStatus = 'Open' | 'In Progress' | 'On Hold' | 'Completed'

export interface WorkOrder {
  id: string
  title: string
  assetType: string
  assignedTech: string
  status: WorkOrderStatus
  dueDate: string
  steps: string[]
  notes: string[]
  escalated: boolean
  escalationReason?: string
}

export interface User {
  id: string
  name: string
  role: string
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: number
}

export interface ChatRequest {
  message: string
  session_id?: string
}

export interface ChatResponse {
  reply: string
  session_id: string
}

export interface ApiError {
  detail: string
}
