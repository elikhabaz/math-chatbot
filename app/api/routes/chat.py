import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.api import (
    ChatHistoryResponse,
    ChatRequest,
    ChatResponse,
    ConversationSummary,
    MessageOut,
)
from app.services import chat_service

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/api/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    try:
        conversation, reply, provider = await chat_service.send_message(
            db=db,
            message=payload.message,
            conversation_id=payload.conversation_id,
            mode=payload.mode,
            topic=payload.topic,
        )
    except Exception:
        logger.exception("Chat processing failed")
        raise HTTPException(status_code=500, detail="الان نتوانستم پاسخ را آماده کنم. کمی بعد دوباره تلاش کن.")
    return ChatResponse(
        conversation_id=conversation.id,
        reply=reply,
        mode=conversation.mode,  # type: ignore[arg-type]
        topic=conversation.topic,
        provider=provider,
    )


@router.get("/api/chat/history", response_model=ChatHistoryResponse)
def history(
    conversation_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ChatHistoryResponse:
    conversations = [
        ConversationSummary.model_validate(item) for item in chat_service.list_conversations(db)
    ]
    messages: list[MessageOut] = []
    if conversation_id:
        conversation = chat_service.get_conversation(db, conversation_id)
        if conversation is None:
            raise HTTPException(status_code=404, detail="گفتگو پیدا نشد.")
        messages = [MessageOut.model_validate(item) for item in conversation.messages]
    return ChatHistoryResponse(
        conversations=conversations,
        messages=messages,
        conversation_id=conversation_id,
    )


@router.delete("/api/chat/history")
def delete_history(
    conversation_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    chat_service.clear_history(db, conversation_id)
    return {"ok": True}
