"""
app/services/conversation_service.py — In-process conversation memory.

Stores per-session message histories so the agent can resolve references
like "it", "that work order", "mark it complete" across turns.

Each session is keyed by a UUID string.  In production this would be a
Redis or database-backed store; for this exercise an in-process dict is
sufficient.
"""

from __future__ import annotations

import uuid
from typing import Dict, List


# Conversation history format matches the OpenAI messages array:
# [{"role": "user"|"assistant", "content": "..."}]
_sessions: Dict[str, List[Dict[str, str]]] = {}


def get_or_create_session(session_id: str | None) -> str:
    """Return an existing session ID or create a new one."""
    if session_id and session_id in _sessions:
        return session_id
    sid = session_id or str(uuid.uuid4())
    _sessions[sid] = []
    return sid


def get_history(session_id: str) -> List[Dict[str, str]]:
    """Return the full message history for a session."""
    return _sessions.get(session_id, [])


def append_user_message(session_id: str, content: str) -> None:
    _sessions[session_id].append({"role": "user", "content": content})


def append_assistant_message(session_id: str, content: str) -> None:
    _sessions[session_id].append({"role": "assistant", "content": content})


def clear_session(session_id: str) -> None:
    _sessions.pop(session_id, None)
