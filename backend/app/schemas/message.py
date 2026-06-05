from datetime import datetime
from pydantic import BaseModel


class AttachmentOut(BaseModel):
    id: int
    filename: str
    mime_type: str
    size: int
    content_preview: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    agent_name: str | None = None
    tool_calls: dict | None = None
    attachments: list[AttachmentOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


class FileInfo(BaseModel):
    filename: str
    mime_type: str = ""
    stored_name: str = ""
    file_path: str = ""
    size: int = 0
    content_preview: str | None = None
    base64: str | None = None


class MessageCreate(BaseModel):
    content: str
    files: list[FileInfo] = []
