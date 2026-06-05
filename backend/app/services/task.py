import datetime

from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.base import SessionLocal
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    model = Task


def execute_task_sync(db: Session, conversation_id: int, text: str, files: list[dict]) -> Task:
    """创建任务记录（同步），状态设为 running，立即返回。"""
    repo = TaskRepository(db)
    task = repo.create(
        conversation_id=conversation_id,
        status="running",
        started_at=datetime.datetime.utcnow(),
    )
    return task


def run_task_async(task_id: int, conversation_id: int, text: str, files: list[dict]):
    """后台执行 orchestrator，完成后更新任务状态。"""
    db = SessionLocal()
    repo = TaskRepository(db)
    try:
        from app.engine.orchestrator import run_orchestrator
        result = run_orchestrator(text, files)
        repo.update(
            task_id,
            status="done",
            sub_tasks={"sub_tasks": result["steps"]},
            result=result["final_result"] or "分析完成",
            completed_at=datetime.datetime.utcnow(),
        )
    except Exception as e:
        repo.update(
            task_id,
            status="failed",
            error_log=str(e),
            completed_at=datetime.datetime.utcnow(),
        )
    finally:
        db.close()


def get_task(db: Session, task_id: int) -> Task | None:
    return TaskRepository(db).get(task_id)
