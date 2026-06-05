import datetime

from sqlalchemy.orm import Session

from app.models.task import Task
from app.repositories.base import BaseRepository
from app.engine.orchestrator import run_orchestrator


class TaskRepository(BaseRepository[Task]):
    model = Task


def execute_task(db: Session, conversation_id: int, text: str, files: list[dict]) -> Task:
    repo = TaskRepository(db)
    task = repo.create(conversation_id=conversation_id, status="running", started_at=datetime.datetime.utcnow())

    try:
        result = run_orchestrator(text, files)
        repo.update(
            task.id,
            status="done",
            sub_tasks=result["plan"],
            result=result["final_result"],
            completed_at=datetime.datetime.utcnow(),
        )
    except Exception as e:
        repo.update(
            task.id,
            status="failed",
            error_log=str(e),
            completed_at=datetime.datetime.utcnow(),
        )

    db.refresh(task)
    return task


def get_task(db: Session, task_id: int) -> Task | None:
    return TaskRepository(db).get(task_id)
