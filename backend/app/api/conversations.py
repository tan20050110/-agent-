from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.schemas.conversation import ConversationCreate, ConversationOut
from app.services.conversation import (
    create_conversation, list_conversations, get_conversation,
    delete_conversation, list_messages,
)
from app.schemas.message import MessageOut

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("")
def create(body: ConversationCreate, db: Session = Depends(get_db)):
    conv = create_conversation(db, title=body.title)
    return {"code": 0, "message": "success", "data": ConversationOut.model_validate(conv).model_dump()}


@router.get("")
def list_all(page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    convs = list_conversations(db, offset=(page - 1) * page_size, limit=page_size)
    return {"code": 0, "message": "success", "data": [ConversationOut.model_validate(c).model_dump() for c in convs]}


@router.get("/{conv_id}")
def get_one(conv_id: int, db: Session = Depends(get_db)):
    conv = get_conversation(db, conv_id)
    if not conv:
        return {"code": -1, "message": "对话不存在", "data": None}
    messages = list_messages(db, conv_id)
    return {
        "code": 0,
        "message": "success",
        "data": {
            **ConversationOut.model_validate(conv).model_dump(),
            "messages": [MessageOut.model_validate(m).model_dump() for m in messages],
        },
    }


@router.delete("/{conv_id}")
def delete_one(conv_id: int, db: Session = Depends(get_db)):
    ok = delete_conversation(db, conv_id)
    if not ok:
        return {"code": -1, "message": "对话不存在", "data": None}
    return {"code": 0, "message": "success", "data": None}
