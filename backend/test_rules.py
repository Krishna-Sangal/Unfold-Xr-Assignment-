"""
test_rules.py — Quick smoke-test for all business rules.
Run from backend/ directory:
  .venv\Scripts\python.exe test_rules.py
"""
import os, sys

# Force UTF-8 output on Windows (avoids UnicodeEncodeError with cp1252)
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# Set placeholder key so Settings doesn't fail at import
os.environ.setdefault("GROQ_API_KEY", "test-key-placeholder")
sys.path.insert(0, os.path.dirname(__file__))

from app.services.tool_service import dispatch
from app.data.store import get_store

store = get_store()
print(f"Current user: {store.current_user.id} ({store.current_user.name})")
print(f"Total orders: {len(store.get_all())}")
print()

PASS = "[PASS]"
FAIL = "[FAIL]"

errors = []

def check(label, cond, detail=""):
    if cond:
        print(f"{PASS} {label}")
    else:
        print(f"{FAIL} {label}  →  {detail}")
        errors.append(label)

# ── 1. Read own order ──────────────────────────────────────────────────────
r = dispatch("get_work_order", '{"id": "WO-001"}')
check("get_work_order(own) succeeds", r.success, r.error)

# ── 2. Read other tech's order (reads are allowed) ─────────────────────────
r = dispatch("get_work_order", '{"id": "WO-004"}')
check("get_work_order(other-tech) allowed for reads", r.success, r.error)

# ── 3. Valid status transition Open → In Progress ──────────────────────────
r = dispatch("update_status", '{"id": "WO-002", "status": "In Progress"}')
check("update_status Open→InProgress (valid)", r.success, r.error)

# ── 4. Invalid jump: In Progress → Completed (skips On Hold) ──────────────
r = dispatch("update_status", '{"id": "WO-002", "status": "Completed"}')
check("update_status InProgress→Completed (rejected)", not r.success, r.error)

# ── 5. Invalid jump: On Hold → skip backwards ─────────────────────────────
r = dispatch("update_status", '{"id": "WO-003", "status": "Open"}')
check("update_status OnHold→Open (rejected)", not r.success, r.error)

# ── 6. Ownership rejection (WO-004 belongs to tech-priya) ─────────────────
r = dispatch("update_status", '{"id": "WO-004", "status": "Completed"}')
check("update_status other-tech order (ownership rejected)", not r.success, r.error)

# ── 7. add_note to own order ───────────────────────────────────────────────
r = dispatch("add_note", '{"id": "WO-001", "text": "Test note"}')
check("add_note(own) succeeds", r.success, r.error)

# ── 8. add_note to other tech's order ─────────────────────────────────────
r = dispatch("add_note", '{"id": "WO-004", "text": "Hacked note"}')
check("add_note(other-tech) ownership rejected", not r.success, r.error)

# ── 9. escalate own order ──────────────────────────────────────────────────
r = dispatch("escalate", '{"id": "WO-001", "reason": "Compressor lockout"}')
check("escalate(own) succeeds", r.success, r.error)

# ── 10. escalate other tech's order ───────────────────────────────────────
r = dispatch("escalate", '{"id": "WO-004", "reason": "Unauthorized"}')
check("escalate(other-tech) ownership rejected", not r.success, r.error)

# ── 11. list my orders ─────────────────────────────────────────────────────
r = dispatch("list_my_work_orders", '{}')
check("list_my_work_orders succeeds", r.success, r.error)
if r.success:
    print(f"       → {len(r.data)} orders belong to {store.current_user.id}")

# ── 12. unknown tool name (hallucinated) ───────────────────────────────────
r = dispatch("delete_everything", '{}')
check("Unknown tool rejected", not r.success, r.error)

# ── 13. malformed JSON arguments ──────────────────────────────────────────
r = dispatch("get_work_order", "NOT_VALID_JSON{{")
check("Malformed JSON rejected", not r.success, r.error)

# ── 14. missing required argument ─────────────────────────────────────────
r = dispatch("update_status", '{"id": "WO-001"}')
check("Missing 'status' argument rejected", not r.success, r.error)

# ── 15. nonexistent work order ────────────────────────────────────────────
r = dispatch("get_work_order", '{"id": "WO-999"}')
check("Nonexistent WO returns error", not r.success, r.error)

print()
if errors:
    print(f"FAILED: {len(errors)} tests failed: {errors}")
    sys.exit(1)
else:
    print(f"ALL {15} TESTS PASSED — business rules are correctly enforced.")
