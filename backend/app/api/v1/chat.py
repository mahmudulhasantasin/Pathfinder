from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.core.rate_limit import limit_by_ip
from app.models.chat import ChatConversation, ChatMessage
from app.models.user import User
from app.schemas.chat import ChatConversationResponse, ChatMessageResponse, ChatSendRequest
from app.services.ai import get_ai_service
from app.services.ai.base import AIConfigurationError, AIProviderError
from app.services.context_builder import build_verified_student_context, has_consent, log_ai_usage

router = APIRouter(prefix="/chat", tags=["AI Career Copilot"])


@router.get("/conversations", response_model=List[ChatConversationResponse])
def list_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(ChatConversation)
        .filter(ChatConversation.user_id == current_user.id)
        .order_by(ChatConversation.updated_at.desc())
        .all()
    )


@router.get("/conversations/{conversation_id}", response_model=ChatConversationResponse)
def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(ChatConversation)
        .filter(ChatConversation.id == conversation_id, ChatConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conv


@router.post("/send", response_model=ChatConversationResponse)
def send_copilot_message(
    payload: ChatSendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    _: None = Depends(limit_by_ip("ai_chat", max_requests=25, window_seconds=60)),
):
    if not has_consent(db, current_user.id, "ai_processing"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="AI processing consent is required to chat with the Career Copilot.",
        )

    if payload.conversation_id:
        conv = (
            db.query(ChatConversation)
            .filter(ChatConversation.id == payload.conversation_id, ChatConversation.user_id == current_user.id)
            .first()
        )
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found.")
    else:
        title = payload.message.strip()[:60] + ("..." if len(payload.message.strip()) > 60 else "")
        conv = ChatConversation(user_id=current_user.id, title=title or "Career Guidance Session")
        db.add(conv)
        db.flush()

    history = [
        {"role": m.role, "content": m.content}
        for m in db.query(ChatMessage)
        .filter(ChatMessage.conversation_id == conv.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    ]

    user_msg = ChatMessage(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="user",
        content=payload.message.strip(),
        structured_metadata={},
    )
    db.add(user_msg)
    db.flush()

    context = build_verified_student_context(db, current_user)
    ai = get_ai_service()

    try:
        result = ai.chat_copilot(context, history, payload.message.strip())
    except AIConfigurationError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail=str(exc))
    except AIProviderError as exc:
        db.rollback()
        log_ai_usage(db, current_user.id, "copilot_chat", ai.provider_name, getattr(ai, "last_usage", {}), False, type(exc).__name__)
        raise HTTPException(status_code=502, detail=str(exc))

    log_ai_usage(db, current_user.id, "copilot_chat", ai.provider_name, getattr(ai, "last_usage", {}), True)

    assistant_msg = ChatMessage(
        conversation_id=conv.id,
        user_id=current_user.id,
        role="assistant",
        content=result["reply"],
        structured_metadata={
            "referenced_facts": result.get("referenced_facts", []),
            "suggested_next_actions": result.get("suggested_next_actions", []),
            "suggested_target_career": result.get("suggested_target_career"),
        },
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(conv)
    return conv


@router.delete("/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conv = (
        db.query(ChatConversation)
        .filter(ChatConversation.id == conversation_id, ChatConversation.user_id == current_user.id)
        .first()
    )
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    db.delete(conv)
    db.commit()
    return {"message": "Conversation deleted."}
