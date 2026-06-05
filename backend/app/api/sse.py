import asyncio
import json

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.orm import Session

from app.models.base import SessionLocal
from app.services.task import get_task
from app.services.conversation import create_agent_message

router = APIRouter(tags=["sse"])


@router.get("/conversations/{conv_id}/tasks/{task_id}/stream")
async def stream_task(conv_id: int, task_id: int, request: Request):
    async def event_generator():
        db = SessionLocal()
        try:
            sent_count = 0
            started = False

            while True:
                if await request.is_disconnected():
                    break

                task = get_task(db, task_id)
                if not task:
                    break

                if task.status == "failed":
                    yield {"event": "task_error", "data": json.dumps({"error": task.error_log}, ensure_ascii=False)}
                    break

                # 获取最新步骤
                steps = task.sub_tasks.get("sub_tasks", []) if task.sub_tasks else []

                # task_start 只发一次
                if not started and steps:
                    yield {
                        "event": "task_start",
                        "data": json.dumps({"task_id": task.id, "sub_tasks": steps}, ensure_ascii=False),
                    }
                    started = True
                    sent_count = len(steps)

                # 发送新产生的步骤
                while sent_count < len(steps):
                    step = steps[sent_count]
                    evt_type = step.get("event", "step_result")
                    evt_data = step.get("data", {})
                    yield {"event": evt_type, "data": json.dumps(evt_data, ensure_ascii=False)}
                    sent_count += 1

                if task.status == "done":
                    yield {"event": "task_done", "data": json.dumps({"summary": task.result}, ensure_ascii=False)}
                    if task.result:
                        create_agent_message(db, conv_id, task.result, "orchestrator")
                    break

                await asyncio.sleep(0.5)
        finally:
            db.close()

    return EventSourceResponse(event_generator())
