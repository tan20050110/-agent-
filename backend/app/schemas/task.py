from datetime import datetime
from pydantic import BaseModel


class TaskOut(BaseModel):
    id: int
    conversation_id: int
    status: str
    sub_tasks: dict | None = None
    result: str | None = None
    error_log: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True
