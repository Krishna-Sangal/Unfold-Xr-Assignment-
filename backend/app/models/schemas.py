"""
app/models/schemas.py — Pydantic models (request/response DTOs and domain types).
"""

from __future__ import annotations

from enum import Enum
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ─────────────────────────────────────────────────────────────────────────────
# Domain enums
# ─────────────────────────────────────────────────────────────────────────────

class WorkOrderStatus(str, Enum):
    OPEN        = "Open"
    IN_PROGRESS = "In Progress"
    ON_HOLD     = "On Hold"
    COMPLETED   = "Completed"


# ─────────────────────────────────────────────────────────────────────────────
# Domain models
# ─────────────────────────────────────────────────────────────────────────────

class User(BaseModel):
    id:   str
    name: str
    role: str


class WorkOrder(BaseModel):
    # Allow in-place mutation by the store layer (update_status, add_note, etc.)
    model_config = ConfigDict(validate_assignment=True)

    id:           str
    title:        str
    assetType:    str
    assignedTech: str
    status:       WorkOrderStatus
    dueDate:      str
    steps:        List[str] = Field(default_factory=list)
    notes:        List[str] = Field(default_factory=list)
    escalated:    bool      = False
    escalationReason: Optional[str] = None


# ─────────────────────────────────────────────────────────────────────────────
# Chat / API request-response
# ─────────────────────────────────────────────────────────────────────────────

class ChatMessage(BaseModel):
    role:    str   # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message:    str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    reply:      str
    session_id: str


# ─────────────────────────────────────────────────────────────────────────────
# Work-order REST endpoints
# ─────────────────────────────────────────────────────────────────────────────

class UpdateStatusRequest(BaseModel):
    status: WorkOrderStatus


class AddNoteRequest(BaseModel):
    text: str


class EscalateRequest(BaseModel):
    reason: str


class WorkOrderResponse(BaseModel):
    success:    bool
    message:    str
    work_order: Optional[WorkOrder] = None


# ─────────────────────────────────────────────────────────────────────────────
# Tool call result wrapper (internal)
# ─────────────────────────────────────────────────────────────────────────────

class ToolResult(BaseModel):
    success:    bool
    message:    str = ""
    data:       Any = None
    error:      Optional[str] = None
