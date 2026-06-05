from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.schemas.message import MessageCreate, MessageOut
from app.services.conversation import create_user_message, list_messages

router = APIRouter(tags=["messages"])


@router.post("/conversations/{conv_id}/messages")
def send_message(conv_id: int, body: MessageCreate, db: Session = Depends(get_db)):
    user_msg = create_user_message(db, conv_id, content=body.content)
    return {
        "code": 0,
        "message": "success",
        "data": {"message_id": user_msg.id, "content": body.content},
    }


@router.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: int, db: Session = Depends(get_db)):
    msgs = list_messages(db, conv_id)
    return {"code": 0, "message": "success", "data": [MessageOut.model_validate(m).model_dump() for m in msgs]}
