"""
app/data/store.py — In-memory work-order store.

Loaded once from work_orders.json at startup; all mutations happen here.
In a production system this would be a database layer.
"""

from __future__ import annotations

import json
from copy import deepcopy
from typing import Dict, List, Optional

from app.config import get_settings
from app.models.schemas import User, WorkOrder, WorkOrderStatus


class WorkOrderStore:
    """Thread-safe (GIL-protected) in-memory store."""

    def __init__(self) -> None:
        settings = get_settings()
        with open(settings.work_orders_file, "r", encoding="utf-8") as f:
            raw = json.load(f)

        self.current_user: User = User(**raw["currentUser"])
        self._orders: Dict[str, WorkOrder] = {
            wo["id"]: WorkOrder(**wo) for wo in raw["workOrders"]
        }

    # ── Read ─────────────────────────────────────────────────────────────────

    def get_by_id(self, order_id: str) -> Optional[WorkOrder]:
        return self._orders.get(order_id)

    def get_all(self) -> List[WorkOrder]:
        return list(self._orders.values())

    def get_assigned_to(self, tech_id: str) -> List[WorkOrder]:
        return [wo for wo in self._orders.values() if wo.assignedTech == tech_id]

    # ── Write ─────────────────────────────────────────────────────────────────

    def update_status(self, order_id: str, status: WorkOrderStatus) -> WorkOrder:
        self._orders[order_id].status = status
        return self._orders[order_id]

    def add_note(self, order_id: str, note: str) -> WorkOrder:
        self._orders[order_id].notes.append(note)
        return self._orders[order_id]

    def set_escalated(self, order_id: str, reason: str) -> WorkOrder:
        wo = self._orders[order_id]
        wo.escalated = True
        wo.escalationReason = reason
        return wo


# Singleton — shared across all requests
_store: Optional[WorkOrderStore] = None


def get_store() -> WorkOrderStore:
    global _store
    if _store is None:
        _store = WorkOrderStore()
    return _store
