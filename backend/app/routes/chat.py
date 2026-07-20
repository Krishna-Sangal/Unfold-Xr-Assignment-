from fastapi import APIRouter, HTTPException

from app.models.schemas import ChatRequest, ChatResponse
from app.services.conversation_service import (
    get_or_create_session,
    get_history,
    append_user_message,
    append_assistant_message,
    clear_session,
)
from app.services.ai_service import run_agent

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(req: ChatRequest) -> ChatResponse:
    """Process a user message and return the assistant's reply."""
    if not req.message.strip():
        raise HTTPException(status_code=422, detail="Message cannot be empty.")

    session_id = get_or_create_session(req.session_id)
    history    = get_history(session_id)

    # Append user turn BEFORE calling the agent so the full history is visible
    append_user_message(session_id, req.message)

    try:
        reply = run_agent(get_history(session_id))
    except Exception as exc:  # noqa: BLE001
        # Roll back the user message so the session stays consistent.
        # A dangling user turn (with no assistant reply) would confuse the
        # model on the next request from this session.
        clear_session(session_id)
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    append_assistant_message(session_id, reply)

    return ChatResponse(reply=reply, session_id=session_id)


@router.delete("/chat/{session_id}", tags=["Chat"])
async def clear_chat(session_id: str):
    """
    Clear all conversation history for the given session.
    Called when the user starts a new chat from the frontend.
    """
    clear_session(session_id)
    return {"cleared": True, "session_id": session_id}

