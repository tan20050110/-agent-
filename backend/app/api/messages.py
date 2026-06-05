from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.schemas.message import MessageCreate, MessageOut, FileInfo
from app.services.conversation import create_user_message, list_messages
from app.services.task import execute_task_sync, run_task_async, get_task
from app.services.file import encode_image_base64

router = APIRouter(tags=["messages"])


def enrich_files(files: list[FileInfo]) -> list[dict]:
    """为图片文件补充 base64 编码"""
    result = []
    for f in files:
        d = f.model_dump()
        if d.get("mime_type", "").startswith("image/") and d.get("file_path"):
            d["base64"] = encode_image_base64(d["file_path"])
        result.append(d)
    return result


@router.post("/conversations/{conv_id}/messages")
def send_message(conv_id: int, body: MessageCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    user_msg = create_user_message(db, conv_id, content=body.content)

    file_data = enrich_files(body.files) if body.files else []
    task = execute_task_sync(db, conv_id, body.content, file_data)  # 先同步创建 task

    # 后台异步执行 orchestrator
    background_tasks.add_task(run_task_async, task.id, conv_id, body.content, file_data)

    return {
        "code": 0,
        "message": "success",
        "data": {
            "message_id": user_msg.id,
            "task_id": task.id,
            "content": body.content,
        },
    }


@router.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: int, db: Session = Depends(get_db)):
    msgs = list_messages(db, conv_id)
    return {"code": 0, "message": "success", "data": [MessageOut.model_validate(m).model_dump() for m in msgs]}
