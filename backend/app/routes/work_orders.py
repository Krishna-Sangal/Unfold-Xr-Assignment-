"""
app/routes/work_orders.py — Work-order REST endpoints.

These endpoints provide direct REST access to work-order operations,
independently of the AI chat.  They apply the same business-rule validators
(ownership, status transition) used by the tool service.

Endpoints:
  GET  /work-orders                 — List current user's orders
  GET  /work-orders/{id}            — Retrieve a single order
  PUT  /work-orders/{id}/status     — Update status
  POST /work-orders/{id}/notes      — Add a note
  POST /work-orders/{id}/escalate   — Escalate
"""

from fastapi import APIRouter, HTTPException

from app.data.store import get_store
from app.models.schemas import (
    UpdateStatusRequest,
    AddNoteRequest,
    EscalateRequest,
    WorkOrderResponse,
    WorkOrder,
)
from app.validators.business_rules import check_ownership, check_status_transition

router = APIRouter(prefix="/work-orders", tags=["Work Orders"])


def _get_wo_or_404(order_id: str) -> WorkOrder:
    wo = get_store().get_by_id(order_id)
    if wo is None:
        raise HTTPException(status_code=404, detail=f"Work order '{order_id}' not found.")
    return wo


@router.get("", response_model=list[WorkOrder])
async def list_my_orders():
    """Return all work orders assigned to the current technician."""
    store = get_store()
    return store.get_assigned_to(store.current_user.id)


@router.get("/{order_id}", response_model=WorkOrder)
async def get_work_order(order_id: str):
    """Retrieve a single work order by ID."""
    return _get_wo_or_404(order_id)


@router.put("/{order_id}/status", response_model=WorkOrderResponse)
async def update_status(order_id: str, body: UpdateStatusRequest):
    """Update a work order's status (enforces ownership + transition rules)."""
    store = get_store()
    wo    = _get_wo_or_404(order_id)

    ownership_err = check_ownership(wo, store.current_user.id)
    if ownership_err:
        raise HTTPException(status_code=403, detail=ownership_err.error)

    transition_err = check_status_transition(wo, body.status)
    if transition_err:
        raise HTTPException(status_code=422, detail=transition_err.error)

    updated = store.update_status(order_id, body.status)
    return WorkOrderResponse(
        success=True,
        message=f"Status updated to '{body.status.value}'.",
        work_order=updated,
    )


@router.post("/{order_id}/notes", response_model=WorkOrderResponse)
async def add_note(order_id: str, body: AddNoteRequest):
    """Append a note to a work order (ownership required)."""
    store = get_store()
    wo    = _get_wo_or_404(order_id)

    ownership_err = check_ownership(wo, store.current_user.id)
    if ownership_err:
        raise HTTPException(status_code=403, detail=ownership_err.error)

    updated = store.add_note(order_id, body.text)
    return WorkOrderResponse(success=True, message="Note added.", work_order=updated)


@router.post("/{order_id}/escalate", response_model=WorkOrderResponse)
async def escalate(order_id: str, body: EscalateRequest):
    """Escalate a work order (ownership required)."""
    store = get_store()
    wo    = _get_wo_or_404(order_id)

    ownership_err = check_ownership(wo, store.current_user.id)
    if ownership_err:
        raise HTTPException(status_code=403, detail=ownership_err.error)

    updated = store.set_escalated(order_id, body.reason)
    return WorkOrderResponse(success=True, message="Work order escalated.", work_order=updated)
