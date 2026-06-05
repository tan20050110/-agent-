import asyncio
import json

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.orm import Session

from app.models.base import SessionLocal
from app.services.task import execute_task
from app.services.conversation import create_user_message, create_agent_message

router = APIRouter(tags=["sse"])


def get_db_sync():
    db = SessionLocal()
    try:
        return db
    except:
        db.close()
        raise


@router.get("/conversations/{conv_id}/messages/stream")
async def stream_task(conv_id: int, request: Request, content: str = ""):
    async def event_generator():
        db = SessionLocal()
        try:
            create_user_message(db, conv_id, content=content)

            task = await asyncio.to_thread(execute_task, db, conv_id, content, [])

            if task.status == "failed":
                yield {"event": "task_error", "data": json.dumps({"error": task.error_log}, ensure_ascii=False)}
                return

            steps = task.sub_tasks.get("sub_tasks", []) if task.sub_tasks else []
            yield {"event": "task_start", "data": json.dumps({"task_id": task.id, "sub_tasks": steps}, ensure_ascii=False)}

            for step in steps:
                yield {"event": "step_start", "data": json.dumps(step, ensure_ascii=False)}
                await asyncio.sleep(0.5)
                yield {
                    "event": "step_result",
                    "data": json.dumps({"agent": step["agent"], "result": f"[{step['agent']}] 分析完成"}, ensure_ascii=False),
                }

            yield {"event": "task_done", "data": json.dumps({"summary": task.result}, ensure_ascii=False)}

            if task.result:
                create_agent_message(db, conv_id, task.result, "orchestrator")
        finally:
            db.close()

    return EventSourceResponse(event_generator())
