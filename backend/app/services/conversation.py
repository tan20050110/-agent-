from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    model = Conversation


class MessageRepository(BaseRepository[Message]):
    model = Message


def create_conversation(db: Session, title: str = "新对话") -> Conversation:
    return ConversationRepository(db).create(title=title)


def list_conversations(db: Session, offset: int = 0, limit: int = 20) -> list[Conversation]:
    return ConversationRepository(db).list(offset=offset, limit=limit)


def get_conversation(db: Session, conv_id: int) -> Conversation | None:
    return ConversationRepository(db).get(conv_id)


def delete_conversation(db: Session, conv_id: int) -> bool:
    return ConversationRepository(db).delete(conv_id)


def list_messages(db: Session, conv_id: int) -> list[Message]:
    return (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
        .all()
    )


def create_user_message(db: Session, conversation_id: int, content: str) -> Message:
    return MessageRepository(db).create(
        conversation_id=conversation_id,
        role="user",
        content=content,
    )


def create_agent_message(db: Session, conversation_id: int, content: str, agent_name: str) -> Message:
    return MessageRepository(db).create(
        conversation_id=conversation_id,
        role="agent",
        content=content,
        agent_name=agent_name,
    )
