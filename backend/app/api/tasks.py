from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.services.task import get_task
from app.schemas.task import TaskOut

router = APIRouter(tags=["tasks"])


@router.get("/conversations/{conv_id}/tasks/{task_id}")
def get_task_status(conv_id: int, task_id: int, db: Session = Depends(get_db)):
    task = get_task(db, task_id)
    if not task:
        return {"code": -1, "message": "任务不存在", "data": None}
    return {"code": 0, "message": "success", "data": TaskOut.model_validate(task).model_dump()}
