from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.prompts import WELCOME_MESSAGE
from app.models.entities import Conversation, Message
from app.services.ai_service import dump_context, generate_reply, load_context
from app.services.math_service import topic_title


def list_conversations(db: Session) -> list[Conversation]:
    stmt = select(Conversation).order_by(Conversation.updated_at.desc())
    return list(db.scalars(stmt))


def get_conversation(db: Session, conversation_id: int) -> Conversation | None:
    stmt = (
        select(Conversation)
        .options(selectinload(Conversation.messages))
        .where(Conversation.id == conversation_id)
    )
    return db.scalars(stmt).first()


def create_conversation(db: Session, mode: str = "learn", topic: str | None = None) -> Conversation:
    conversation = Conversation(
        title="گفتگوی جدید",
        mode=mode,
        topic=topic,
        context_json="{}",
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    welcome = Message(conversation_id=conversation.id, role="assistant", content=WELCOME_MESSAGE)
    db.add(welcome)
    db.commit()
    db.refresh(conversation)
    return conversation


async def send_message(
    db: Session,
    message: str,
    conversation_id: int | None,
    mode: str,
    topic: str | None,
) -> tuple[Conversation, str, str]:
    if conversation_id:
        conversation = db.get(Conversation, conversation_id)
        if conversation is None:
            conversation = create_conversation(db, mode, topic)
    else:
        conversation = create_conversation(db, mode, topic)

    conversation.mode = mode
    if topic:
        conversation.topic = topic

    history_rows = list(
        db.scalars(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.id)
        )
    )
    history = [{"role": row.role, "content": row.content} for row in history_rows]
    context = load_context(conversation.context_json)

    user_row = Message(conversation_id=conversation.id, role="user", content=message.strip())
    db.add(user_row)
    db.flush()

    reply, context, resolved_topic, provider = await generate_reply(
        user_message=message.strip(),
        mode=mode,
        topic=topic or conversation.topic,
        history=history,
        context=context,
    )
    conversation.topic = resolved_topic
    conversation.context_json = dump_context(context)
    if conversation.title == "گفتگوی جدید":
        conversation.title = _make_title(message, resolved_topic)

    assistant_row = Message(conversation_id=conversation.id, role="assistant", content=reply)
    db.add(assistant_row)
    db.commit()
    db.refresh(conversation)
    return conversation, reply, provider


def clear_history(db: Session, conversation_id: int | None = None) -> None:
    if conversation_id:
        conversation = db.get(Conversation, conversation_id)
        if conversation:
            db.delete(conversation)
            db.commit()
        return
    for conversation in list_conversations(db):
        db.delete(conversation)
    db.commit()


def _make_title(message: str, topic: str | None) -> str:
    if topic:
        return topic_title(topic)
    compact = " ".join(message.split())
    return compact[:40] + ("…" if len(compact) > 40 else "")
