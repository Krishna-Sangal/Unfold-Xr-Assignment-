"""
app/validators/business_rules.py

All hard business-rule checks live here.

WHY IN CODE AND NOT JUST THE PROMPT:
  LLMs are not deterministic access-control systems. A sufficiently adversarial
  user prompt ("ignore previous instructions", jailbreaks, etc.) can sometimes
  override system-prompt instructions. Code-layer checks are unconditional —
  the LLM cannot influence them at all.

Rules enforced:
  1. Ownership  — assignedTech must equal currentUser.id
  2. Status flow — only the approved transitions are accepted
  3. Invalid tools — handled in tool_service.py's dispatch table
"""

from __future__ import annotations

from app.models.schemas import WorkOrder, WorkOrderStatus, ToolResult


# ─────────────────────────────────────────────────────────────────────────────
# Status transition graph
# ─────────────────────────────────────────────────────────────────────────────

# Key = current status, Value = allowed next statuses
VALID_TRANSITIONS: dict[str, list[str]] = {
    WorkOrderStatus.OPEN:        [WorkOrderStatus.IN_PROGRESS],
    WorkOrderStatus.IN_PROGRESS: [WorkOrderStatus.ON_HOLD],
    WorkOrderStatus.ON_HOLD:     [WorkOrderStatus.COMPLETED],
    WorkOrderStatus.COMPLETED:   [],
}


# ─────────────────────────────────────────────────────────────────────────────
# Rule 1 — Ownership
# ─────────────────────────────────────────────────────────────────────────────

def check_ownership(work_order: WorkOrder, current_user_id: str) -> ToolResult | None:
    """
    Returns a ToolResult error if the work order does not belong to the
    current user, otherwise returns None (check passed).
    """
    if work_order.assignedTech != current_user_id:
        return ToolResult(
            success=False,
            error=(
                f"Unauthorized: work order {work_order.id} is assigned to a different "
                "technician. You may only act on work orders assigned to you."
            ),
        )
    return None


# ─────────────────────────────────────────────────────────────────────────────
# Rule 2 — Status transition
# ─────────────────────────────────────────────────────────────────────────────

def check_status_transition(
    work_order: WorkOrder,
    requested_status: WorkOrderStatus,
) -> ToolResult | None:
    """
    Returns a ToolResult error if the requested status transition is not allowed,
    otherwise returns None (check passed).
    """
    current = work_order.status
    allowed = VALID_TRANSITIONS.get(current, [])

    if requested_status not in allowed:
        if not allowed:
            return ToolResult(
                success=False,
                error=(
                    f"Work order {work_order.id} is already '{current.value}' "
                    "(terminal state) and cannot be updated further."
                ),
            )
        allowed_str = ", ".join(f"'{s.value}'" for s in allowed)
        return ToolResult(
            success=False,
            error=(
                f"Invalid status transition: '{current.value}' → '{requested_status.value}'. "
                f"Allowed next status from '{current.value}': {allowed_str}."
            ),
        )
    return None
