"""
app/services/tool_service.py — Concrete tool implementations.

DESIGN PRINCIPLE — Defense in depth:
  Business rules are enforced HERE in Python, not only in the LLM prompt.
  The call order for every mutating tool is:

    1. Look up the work order (404 check).
    2. check_ownership()  → reject if not the current user's order.
    3. check_status_transition()  → reject if the transition is invalid.
    4. Mutate the store.
    5. Return a typed ToolResult.

  The LLM cannot skip steps 2-3 because they execute unconditionally in
  Python, regardless of what the model was told in the conversation.

Tool dispatch table:
  Only tool names present in TOOL_DISPATCH can be executed.
  Any unknown (hallucinated) name is caught by ai_service.py before
  reaching here.
"""

from __future__ import annotations

import json
from typing import Any, Callable, Dict

from app.data.store import get_store
from app.models.schemas import ToolResult, WorkOrderStatus
from app.validators.business_rules import check_ownership, check_status_transition


# ─────────────────────────────────────────────────────────────────────────────
# Helper — fetch work order or return 404 ToolResult
# ─────────────────────────────────────────────────────────────────────────────

def _get_or_404(order_id: str) -> tuple:
    wo = get_store().get_by_id(order_id)
    if wo is None:
        return None, ToolResult(
            success=False,
            error=f"Work order '{order_id}' does not exist.",
        )
    return wo, None


# ─────────────────────────────────────────────────────────────────────────────
# Tool implementations
# ─────────────────────────────────────────────────────────────────────────────

def tool_get_work_order(args: Dict[str, Any]) -> ToolResult:
    """Read-only look-up — no ownership restriction needed."""
    order_id: str = args.get("id", "").strip()
    if not order_id:
        return ToolResult(success=False, error="Missing required argument: 'id'.")

    wo, err = _get_or_404(order_id)
    if err:
        return err

    return ToolResult(success=True, message=f"Work order {order_id} retrieved.", data=wo.model_dump())


def tool_list_my_work_orders(args: Dict[str, Any]) -> ToolResult:
    """Return all orders assigned to the current technician."""
    store = get_store()
    orders = store.get_assigned_to(store.current_user.id)
    return ToolResult(
        success=True,
        message=f"Found {len(orders)} work order(s) assigned to you.",
        data=[wo.model_dump() for wo in orders],
    )


def tool_update_status(args: Dict[str, Any]) -> ToolResult:
    """
    Change a work order's status.
    Rules enforced (in order):
      1. Work order exists.
      2. Ownership — assignedTech == currentUser.id.
      3. Status transition is valid per the approved workflow.
    """
    order_id: str = args.get("id", "").strip()
    status_str: str = args.get("status", "").strip()

    if not order_id or not status_str:
        return ToolResult(success=False, error="Missing required arguments: 'id' and/or 'status'.")

    # Validate status value
    try:
        new_status = WorkOrderStatus(status_str)
    except ValueError:
        valid = [s.value for s in WorkOrderStatus]
        return ToolResult(
            success=False,
            error=f"'{status_str}' is not a valid status. Valid values: {valid}.",
        )

    wo, err = _get_or_404(order_id)
    if err:
        return err

    # Rule 1 — Ownership
    ownership_err = check_ownership(wo, get_store().current_user.id)
    if ownership_err:
        return ownership_err

    # Rule 2 — Status transition
    transition_err = check_status_transition(wo, new_status)
    if transition_err:
        return transition_err

    updated = get_store().update_status(order_id, new_status)
    return ToolResult(
        success=True,
        message=f"Work order {order_id} status updated to '{new_status.value}'.",
        data=updated.model_dump(),
    )


def tool_add_note(args: Dict[str, Any]) -> ToolResult:
    """Attach a note to a work order. Requires ownership."""
    order_id: str = args.get("id", "").strip()
    text: str = args.get("text", "").strip()

    if not order_id or not text:
        return ToolResult(success=False, error="Missing required arguments: 'id' and/or 'text'.")

    wo, err = _get_or_404(order_id)
    if err:
        return err

    ownership_err = check_ownership(wo, get_store().current_user.id)
    if ownership_err:
        return ownership_err

    updated = get_store().add_note(order_id, text)
    return ToolResult(
        success=True,
        message=f"Note added to work order {order_id}.",
        data=updated.model_dump(),
    )


def tool_escalate(args: Dict[str, Any]) -> ToolResult:
    """Flag a work order for supervisor review. Requires ownership."""
    order_id: str = args.get("id", "").strip()
    reason: str = args.get("reason", "").strip()

    if not order_id or not reason:
        return ToolResult(success=False, error="Missing required arguments: 'id' and/or 'reason'.")

    wo, err = _get_or_404(order_id)
    if err:
        return err

    ownership_err = check_ownership(wo, get_store().current_user.id)
    if ownership_err:
        return ownership_err

    updated = get_store().set_escalated(order_id, reason)
    return ToolResult(
        success=True,
        message=f"Work order {order_id} escalated. Reason: {reason}",
        data=updated.model_dump(),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Dispatch table — ONLY these names can be called
# Any name not listed here is an unknown / hallucinated tool.
# ─────────────────────────────────────────────────────────────────────────────

TOOL_DISPATCH: Dict[str, Callable[[Dict[str, Any]], ToolResult]] = {
    "get_work_order":      tool_get_work_order,
    "list_my_work_orders": tool_list_my_work_orders,
    "update_status":       tool_update_status,
    "add_note":            tool_add_note,
    "escalate":            tool_escalate,
}


def dispatch(tool_name: str, raw_args: str) -> ToolResult:
    """
    Entry point called by ai_service.py for every tool call the LLM emits.

    Handles:
      - Unknown tool names (Rule 3 — Invalid Tool Protection)
      - Malformed JSON arguments
      - Runtime errors inside the tool
    """
    # Rule 3a — Unknown tool name
    handler = TOOL_DISPATCH.get(tool_name)
    if handler is None:
        return ToolResult(
            success=False,
            error=(
                f"Unknown tool '{tool_name}'. "
                "Only registered tools may be invoked."
            ),
        )

    # Rule 3b — Malformed arguments
    try:
        args: Dict[str, Any] = json.loads(raw_args) if raw_args else {}
    except json.JSONDecodeError as exc:
        return ToolResult(
            success=False,
            error=f"Malformed tool arguments (invalid JSON): {exc}.",
        )

    # Rule 3c — Runtime errors inside the tool
    try:
        return handler(args)
    except Exception as exc:  # noqa: BLE001
        return ToolResult(
            success=False,
            error=f"Tool execution failed unexpectedly: {exc}.",
        )
