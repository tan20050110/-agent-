# 多模态智能体协助平台 — 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个多模态智能体协作平台，用户提交文字+文件，多个AI Agent自动分工协作并流式返回结果。

**Architecture:** FastAPI后端分层架构（API层 → 服务层 → Agent编排引擎 → 基础设施层），React前端SSE流式消费，DeepSeek V4 Pro驱动所有Agent，LangGraph编排协作流程。

**Tech Stack:** Python FastAPI, LangGraph, SQLAlchemy, React 18 + TypeScript, Ant Design, Zustand, Docker

---

## 模块一：项目骨架 & 基础设施 (Task 1-6)

### Task 1: 项目根目录初始化

**Files:**
- Create: `F:\知识问答库\platform\backend\pyproject.toml`
- Create: `F:\知识问答库\platform\Dockerfile`
- Create: `F:\知识问答库\platform\docker-compose.yml`
- Create: `F:\知识问答库\platform\.gitignore`
- Create: `F:\知识问答库\platform\README.md`

- [ ] **Step 1: 创建 backend/pyproject.toml**

```toml
[project]
name = "agent-platform"
version = "0.1.0"
description = "多模态智能体协助平台"
requires-python = ">=3.11"
dependencies = [
    "fastapi[standard]>=0.115.0",
    "uvicorn[standard]>=0.34.0",
    "sqlalchemy>=2.0.0",
    "alembic>=1.14.0",
    "pydantic>=2.0.0",
    "pydantic-settings>=2.0.0",
    "python-multipart>=0.0.18",
    "aiofiles>=24.0.0",
    "langgraph>=0.2.0",
    "langchain-core>=0.3.0",
    "openai>=1.0.0",
    "PyPDF2>=3.0.0",
    "pdfplumber>=0.11.0",
    "openpyxl>=3.1.0",
    "Pillow>=11.0.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.0",
    "httpx>=0.28.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.24.0",
    "httpx>=0.28.0",
]

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests"]
```

- [ ] **Step 2: 创建 Dockerfile**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY backend/pyproject.toml .
RUN pip install --no-cache-dir -e ".[dev]" && pip install uvicorn

COPY backend/ .

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

- [ ] **Step 3: 创建 docker-compose.yml**

```yaml
version: "3.9"

services:
  backend:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - ./uploads:/app/uploads
    environment:
      - DATABASE_URL=sqlite:///./data/app.db
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - DEEPSEEK_BASE_URL=${DEEPSEEK_BASE_URL:-https://api.deepseek.com}
      - UPLOAD_DIR=/app/uploads
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    image: node:22-alpine
    working_dir: /app
    volumes:
      - ./frontend:/app
    ports:
      - "5173:5173"
    command: sh -c "npm install && npm run dev -- --host 0.0.0.0"
```

- [ ] **Step 4: 创建 .gitignore**

```
__pycache__/
*.py[cod]
*.db
.env
uploads/
node_modules/
dist/
.vite/
.venv/
```

- [ ] **Step 5: 创建 README.md 骨架**

```markdown
# 多模态智能体协助平台

## 快速启动

### Docker

```bash
cp .env.example .env  # 填写 DEEPSEEK_API_KEY
docker compose up -d
```

访问 http://localhost:5173

### 本地开发

```bash
# 后端
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev
```
```

- [ ] **Step 6: 创建 .env.example**

```
DEEPSEEK_API_KEY=your_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

- [ ] **Step 7: Commit**

```bash
git init
git add -A
git commit -m "feat: init project skeleton with Docker and pyproject.toml"
```

---

### Task 2: FastAPI 应用入口 + 配置

**Files:**
- Create: `F:\知识问答库\platform\backend\app\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\config.py`
- Create: `F:\知识问答库\platform\backend\app\main.py`

- [ ] **Step 1: 创建 config.py**

```python
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Agent Platform"
    debug: bool = True

    database_url: str = "sqlite:///./data/app.db"
    upload_dir: str = "./uploads"

    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    class Config:
        env_file = ".env"


settings = Settings()
```

- [ ] **Step 2: 创建 main.py**

```python
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models.base import engine, Base
from app.middleware.logging import LoggingMiddleware
from app.middleware.error_handler import register_error_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    import os
    os.makedirs(settings.upload_dir, exist_ok=True)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)
register_error_handlers(app)


@app.get("/health")
def health():
    return {"status": "ok"}
```

- [ ] **Step 3: 运行验证**

```bash
cd F:/知识问答库/platform/backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
# 访问 http://localhost:8000/health → {"status":"ok"}
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/__init__.py backend/app/config.py backend/app/main.py
git commit -m "feat: FastAPI app entry point with config"
```

---

### Task 3: 数据库模型 + 连接

**Files:**
- Create: `F:\知识问答库\platform\backend\app\models\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\models\base.py`
- Create: `F:\知识问答库\platform\backend\app\models\conversation.py`
- Create: `F:\知识问答库\platform\backend\app\models\message.py`
- Create: `F:\知识问答库\platform\backend\app\models\attachment.py`
- Create: `F:\知识问答库\platform\backend\app\models\task.py`

- [ ] **Step 1: 创建 models/__init__.py**

```python
from app.models.base import Base, engine, get_db
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.attachment import Attachment
from app.models.task import Task

__all__ = ["Base", "engine", "get_db", "Conversation", "Message", "Attachment", "Task"]
```

- [ ] **Step 2: 创建 models/base.py**

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from app.config import settings

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    echo=settings.debug,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- [ ] **Step 3: 创建 models/conversation.py**

```python
import datetime

from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), default="新对话")
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    messages: Mapped[list["Message"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")
    tasks: Mapped[list["Task"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")
```

- [ ] **Step 4: 创建 models/message.py**

```python
import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # "user" | "agent"
    content: Mapped[str] = mapped_column(Text, default="")
    agent_name: Mapped[str | None] = mapped_column(String(100))
    tool_calls: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())

    conversation: Mapped["Conversation"] = relationship(back_populates="messages")
    attachments: Mapped[list["Attachment"]] = relationship(back_populates="message", cascade="all, delete-orphan")
```

- [ ] **Step 5: 创建 models/attachment.py**

```python
import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("messages.id"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255))
    file_path: Mapped[str] = mapped_column(String(500))
    mime_type: Mapped[str] = mapped_column(String(100))
    size: Mapped[int] = mapped_column(Integer)
    content_preview: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())

    message: Mapped["Message"] = relationship(back_populates="attachments")
```

- [ ] **Step 6: 创建 models/task.py**

```python
import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conversation_id: Mapped[int] = mapped_column(ForeignKey("conversations.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|running|done|failed
    sub_tasks: Mapped[dict | None] = mapped_column(JSON)
    result: Mapped[str | None] = mapped_column(Text)
    error_log: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime.datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())

    conversation: Mapped["Conversation"] = relationship(back_populates="tasks")
```

- [ ] **Step 7: 验证模型创建**

```bash
cd F:/知识问答库/platform/backend
python -c "from app.models import Base, engine; Base.metadata.create_all(bind=engine); print('Tables created')"
```

- [ ] **Step 8: Commit**

```bash
git add backend/app/models/
git commit -m "feat: database models (Conversation, Message, Attachment, Task)"
```

---

### Task 4: Repository 抽象层 + Pydantic Schemas

**Files:**
- Create: `F:\知识问答库\platform\backend\app\repositories\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\repositories\base.py`
- Create: `F:\知识问答库\platform\backend\app\schemas\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\schemas\conversation.py`
- Create: `F:\知识问答库\platform\backend\app\schemas\message.py`
- Create: `F:\知识问答库\platform\backend\app\schemas\task.py`
- Create: `F:\知识问答库\platform\backend\app\schemas\common.py`

- [ ] **Step 1: 创建 schemas/common.py**

```python
from pydantic import BaseModel


class APIResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: object | None = None


class Pagination(BaseModel):
    page: int = 1
    page_size: int = 20
    total: int = 0
```

- [ ] **Step 2: 创建 schemas/conversation.py**

```python
from datetime import datetime
from pydantic import BaseModel


class ConversationCreate(BaseModel):
    title: str = "新对话"


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

- [ ] **Step 3: 创建 schemas/message.py**

```python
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


class MessageCreate(BaseModel):
    content: str
```

- [ ] **Step 4: 创建 schemas/task.py**

```python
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
```

- [ ] **Step 5: 创建 repositories/base.py**

```python
from typing import TypeVar, Generic, Type

from sqlalchemy.orm import Session

from app.models.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    model: Type[T]

    def __init__(self, db: Session):
        self.db = db

    def get(self, id: int) -> T | None:
        return self.db.get(self.model, id)

    def list(self, offset: int = 0, limit: int = 20) -> list[T]:
        return self.db.query(self.model).order_by(self.model.created_at.desc()).offset(offset).limit(limit).all()

    def create(self, **kwargs) -> T:
        obj = self.model(**kwargs)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, id: int) -> bool:
        obj = self.get(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def update(self, id: int, **kwargs) -> T | None:
        obj = self.get(id)
        if obj:
            for key, value in kwargs.items():
                setattr(obj, key, value)
            self.db.commit()
            self.db.refresh(obj)
        return obj
```

- [ ] **Step 6: Commit**

```bash
git add backend/app/schemas/ backend/app/repositories/
git commit -m "feat: repository base and pydantic schemas"
```

---

### Task 5: 中间件（日志 + 错误处理）

**Files:**
- Create: `F:\知识问答库\platform\backend\app\middleware\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\middleware\logging.py`
- Create: `F:\知识问答库\platform\backend\app\middleware\error_handler.py`

- [ ] **Step 1: 创建 middleware/logging.py**

```python
import time
import logging

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("agent-platform")


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.time()
        response = await call_next(request)
        elapsed = time.time() - start
        logger.info(f"{request.method} {request.url.path} → {response.status_code} ({elapsed:.3f}s)")
        return response
```

- [ ] **Step 2: 创建 middleware/error_handler.py**

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


def register_error_handlers(app: FastAPI):
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"code": -1, "message": str(exc), "data": None},
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(
            status_code=400,
            content={"code": -1, "message": str(exc), "data": None},
        )
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/middleware/
git commit -m "feat: logging middleware and global error handler"
```

---

### Task 6: 文件上传 API + 预处理（PDF/Excel/图片）

**Files:**
- Create: `F:\知识问答库\platform\backend\app\api\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\api\files.py`
- Create: `F:\知识问答库\platform\backend\app\services\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\services\file.py`

- [ ] **Step 1: 创建 services/file.py**

```python
import os
import uuid
import base64
from io import BytesIO

from PyPDF2 import PdfReader
from PIL import Image

from app.config import settings


def extract_pdf_text(file_path: str) -> str:
    reader = PdfReader(file_path)
    texts = []
    for page in reader.pages[:5]:
        t = page.extract_text()
        if t:
            texts.append(t)
    return "\n".join(texts)


def extract_excel_text(file_path: str) -> str:
    import openpyxl
    wb = openpyxl.load_workbook(file_path, data_only=True)
    texts = []
    for sheet_name in wb.sheetnames[:3]:
        ws = wb[sheet_name]
        texts.append(f"[Sheet: {sheet_name}]")
        for row in ws.iter_rows(values_only=True):
            texts.append("\t".join(str(c) if c is not None else "" for c in row))
    return "\n".join(texts)


def encode_image_base64(file_path: str) -> str:
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_preview(filepath: str, mime: str) -> str | None:
    if mime == "application/pdf":
        return extract_pdf_text(filepath)
    if mime in ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "application/vnd.ms-excel"):
        return extract_excel_text(filepath)
    return None


def save_upload(content: bytes, filename: str) -> tuple[str, str]:
    ext = os.path.splitext(filename)[1] or ".bin"
    name = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.upload_dir, name)
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(path, "wb") as f:
        f.write(content)
    return path, name
```

- [ ] **Step 2: 创建 api/files.py**

```python
from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.services.file import save_upload, get_preview, encode_image_base64

router = APIRouter(prefix="/files", tags=["files"])


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    file_path, stored_name = save_upload(content, file.filename)

    preview = get_preview(file_path, file.content_type)

    return {
        "code": 0,
        "message": "success",
        "data": {
            "filename": file.filename,
            "stored_name": stored_name,
            "file_path": file_path,
            "mime_type": file.content_type,
            "size": len(content),
            "content_preview": preview,
        },
    }
```

- [ ] **Step 3: 注册路由到 main.py**

```python
# 在 main.py 的 lifespan 之后，app 定义之后添加
from app.api.files import router as files_router

app.include_router(files_router, prefix="/api/v1")
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/services/ backend/app/api/
git commit -m "feat: file upload API with PDF/Excel/image preprocessing"
```

---

## 模块二：Agent 编排引擎 (Task 7-12)

### Task 7: DeepSeek LLM 客户端封装

**Files:**
- Create: `F:\知识问答库\platform\backend\app\engine\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\engine\llm.py`

- [ ] **Step 1: 创建 engine/llm.py**

```python
from openai import OpenAI

from app.config import settings


def get_client() -> OpenAI:
    return OpenAI(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
    )


def chat_sync(messages: list[dict], model: str | None = None) -> str:
    client = get_client()
    resp = client.chat.completions.create(
        model=model or settings.deepseek_model,
        messages=messages,
        temperature=0.7,
    )
    return resp.choices[0].message.content or ""


def chat_stream(messages: list[dict], model: str | None = None):
    client = get_client()
    stream = client.chat.completions.create(
        model=model or settings.deepseek_model,
        messages=messages,
        temperature=0.7,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/engine/
git commit -m "feat: DeepSeek LLM client with sync and stream support"
```

---

### Task 8: Agent 基类

**Files:**
- Create: `F:\知识问答库\platform\backend\app\engine\agents\__init__.py`
- Create: `F:\知识问答库\platform\backend\app\engine\agents\base.py`

- [ ] **Step 1: 创建 agents/base.py**

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AgentInput:
    text: str = ""
    files: list[dict] = field(default_factory=list)
    context: str = ""


@dataclass
class AgentOutput:
    agent_name: str
    content: str
    metadata: dict = field(default_factory=dict)


class BaseAgent(ABC):
    name: str = "base"
    system_prompt: str = ""

    @abstractmethod
    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        ...

    def run(self, agent_input: AgentInput) -> AgentOutput:
        from app.engine.llm import chat_sync

        messages = self.build_messages(agent_input)
        result = chat_sync(messages)
        return AgentOutput(agent_name=self.name, content=result)

    def run_stream(self, agent_input: AgentInput):
        from app.engine.llm import chat_stream

        messages = self.build_messages(agent_input)
        yield from chat_stream(messages)
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/engine/agents/
git commit -m "feat: BaseAgent with sync and stream execution"
```

---

### Task 9: 文档分析 Agent + 视觉理解 Agent + 通用 Agent

**Files:**
- Create: `F:\知识问答库\platform\backend\app\engine\agents\document.py`
- Create: `F:\知识问答库\platform\backend\app\engine\agents\vision.py`
- Create: `F:\知识问答库\platform\backend\app\engine\agents\general.py`

- [ ] **Step 1: 创建 agents/document.py**

```python
from app.engine.agents.base import BaseAgent, AgentInput


class DocumentAgent(BaseAgent):
    name = "document_analyst"
    system_prompt = (
        "你是一位专业的文档分析师。你的任务是对提供的文档内容进行深入分析:"
        "提取关键数据、识别趋势和模式、发现异常值、归纳核心结论。"
        "请用结构清晰、数据支撑的方式呈现你的分析结果。"
    )

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        parts = [self.system_prompt]
        if agent_input.context:
            parts.append(f"上下文背景:\n{agent_input.context}")
        if agent_input.text:
            parts.append(f"文档内容:\n{agent_input.text}")
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": "\n\n".join(parts[1:])},
        ]
```

- [ ] **Step 2: 创建 agents/vision.py**

```python
from app.engine.agents.base import BaseAgent, AgentInput


class VisionAgent(BaseAgent):
    name = "vision_analyst"
    system_prompt = (
        "你是一位专业的图像分析师。仔细观察提供的图片，描述其中的内容、细节、"
        "构图、文字信息、图表数据等。如果是图表，解读其趋势和含义。"
        "请用客观、详实的语言描述你看到的一切。"
    )

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        user_content: list[dict] = []

        for f in agent_input.files:
            if f.get("mime_type", "").startswith("image/"):
                user_content.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{f['mime_type']};base64,{f.get('base64', '')}"}
                })

        user_content.append({"type": "text", "text": agent_input.text or "请分析以上图片"})

        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]
```

- [ ] **Step 3: 创建 agents/general.py**

```python
from app.engine.agents.base import BaseAgent, AgentInput


class GeneralAgent(BaseAgent):
    name = "general_synthesizer"
    system_prompt = (
        "你是一位综合分析师。你的任务是将多个专业分析师的结论整合成一份"
        "完整、连贯的报告。保持逻辑清晰，指出各项分析之间的关联，"
        "给出最终的建议或总结。不要遗漏任何重要发现。"
    )

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        parts = [self.system_prompt]
        if agent_input.context:
            parts.append(f"任务上下文:\n{agent_input.context}")
        if agent_input.text:
            parts.append(f"各Agent分析结果:\n{agent_input.text}")
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": "\n\n".join(parts[1:])},
        ]
```

- [ ] **Step 4: Commit**

```bash
git add backend/app/engine/agents/
git commit -m "feat: DocumentAgent, VisionAgent, GeneralAgent with role-specific prompts"
```

---

### Task 10: Agent 编排器 (Orchestrator with LangGraph)

**Files:**
- Create: `F:\知识问答库\platform\backend\app\engine\orchestrator.py`

- [ ] **Step 1: 创建 engine/orchestrator.py**

```python
import json
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END

from app.engine.llm import chat_sync, chat_stream
from app.engine.agents.document import DocumentAgent
from app.engine.agents.vision import VisionAgent
from app.engine.agents.general import GeneralAgent
from app.engine.agents.base import AgentInput


class AgentState(TypedDict):
    user_text: str
    files: list[dict]
    plan: dict | None
    doc_result: str
    vision_result: str
    final_result: str
    steps: list[dict]
    error: str


def has_documents(state: AgentState) -> bool:
    for f in state["files"]:
        mime = f.get("mime_type", "")
        if "pdf" in mime or "excel" in mime or "sheet" in mime:
            return True
    return False


def has_images(state: AgentState) -> bool:
    for f in state["files"]:
        if f.get("mime_type", "").startswith("image/"):
            return True
    return False


def plan_task(state: AgentState) -> AgentState:
    """调用 LLM 分析任务，拆解为子任务"""
    prompt = f"""分析以下用户任务，判断需要哪些Agent来处理，输出JSON格式。
用户输入: {state["user_text"]}
文件信息: {json.dumps([{"filename": f["filename"], "mime_type": f["mime_type"]} for f in state["files"]], ensure_ascii=False)}

输出格式: {{"sub_tasks": [{{"agent": "document|vision|general", "description": "..."}}]}}"""

    result = chat_sync([{"role": "user", "content": prompt}])

    try:
        plan = json.loads(result.strip().removeprefix("```json").removesuffix("```").strip())
    except json.JSONDecodeError:
        plan = {"sub_tasks": [{"agent": "general", "description": "综合分析"}]}

    state["plan"] = plan
    state["steps"] = [{"event": "task_start", "data": plan}]
    return state


def run_document_agent(state: AgentState) -> AgentState:
    agent = DocumentAgent()
    text_parts = [state["user_text"]]
    for f in state["files"]:
        preview = f.get("content_preview", "")
        if preview:
            text_parts.append(f"[文件: {f['filename']}]\n{preview}")

    output = agent.run(AgentInput(text="\n\n".join(text_parts)))
    state["doc_result"] = output.content
    state["steps"].append({"event": "step_result", "data": {"agent": agent.name, "result": output.content}})
    return state


def run_vision_agent(state: AgentState) -> AgentState:
    agent = VisionAgent()
    image_files = [f for f in state["files"] if f.get("mime_type", "").startswith("image/")]
    output = agent.run(AgentInput(text=state["user_text"], files=image_files))
    state["vision_result"] = output.content
    state["steps"].append({"event": "step_result", "data": {"agent": agent.name, "result": output.content}})
    return state


def synthesize(state: AgentState) -> AgentState:
    agent = GeneralAgent()
    parts = [f"用户任务: {state['user_text']}"]
    if state.get("doc_result"):
        parts.append(f"[文档分析结果]\n{state['doc_result']}")
    if state.get("vision_result"):
        parts.append(f"[图像分析结果]\n{state['vision_result']}")

    output = agent.run(AgentInput(text="\n\n".join(parts)))
    state["final_result"] = output.content
    state["steps"].append({"event": "task_done", "data": {"summary": output.content}})
    return state


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("plan", plan_task)
    graph.add_node("doc_agent", run_document_agent)
    graph.add_node("vision_agent", run_vision_agent)
    graph.add_node("synthesize", synthesize)

    graph.set_entry_point("plan")

    def route_after_plan(state: AgentState) -> list[str]:
        tasks = [t["agent"] for t in state["plan"]["sub_tasks"]]

        if "document" in tasks or "doc" in tasks:
            return ["doc_agent", "vision_agent"] if "vision" in tasks else ["doc_agent"]
        if "vision" in tasks:
            return ["vision_agent"]
        return ["synthesize"]

    graph.add_conditional_edges("plan", route_after_plan)

    graph.add_edge("doc_agent", "synthesize")
    graph.add_edge("vision_agent", "synthesize")
    graph.add_edge("synthesize", END)

    return graph.compile()


def run_orchestrator(text: str, files: list[dict]) -> AgentState:
    app = build_graph()
    initial_state: AgentState = {
        "user_text": text,
        "files": files,
        "plan": None,
        "doc_result": "",
        "vision_result": "",
        "final_result": "",
        "steps": [],
        "error": "",
    }
    result = app.invoke(initial_state)
    return result
```

- [ ] **Step 2: Commit**

```bash
git add backend/app/engine/orchestrator.py
git commit -m "feat: LangGraph orchestrator with task planning and agent routing"
```

---

### Task 11: Task 服务层（编排调用 + 结果持久化）

**Files:**
- Create: `F:\知识问答库\platform\backend\app\services\task.py`
- Create: `F:\知识问答库\platform\backend\app\services\conversation.py`

- [ ] **Step 1: 创建 services/task.py**

```python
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
```

- [ ] **Step 2: 创建 services/conversation.py**

```python
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository[Conversation]):
    model = Conversation


class MessageRepository(BaseRepository[Message]):
    model = Message


def create_conversation(db: Session, title: str = "新对话") -> Conversation:
    return ConversationRepository(db).create(title=title)


def list_conversations(db: Session, offset: int = 0, limit: int = 20) -> list[Conversation]:
    return ConversationRepository(db).list(offset=offset, limit=limit)


def get_conversation(db: Session, conv_id: int) -> Conversation | None:
    return ConversationRepository(db).get(conv_id)


def delete_conversation(db: Session, conv_id: int) -> bool:
    return ConversationRepository(db).delete(conv_id)


def list_messages(db: Session, conv_id: int) -> list[Message]:
    return (
        db.query(Message)
        .filter(Message.conversation_id == conv_id)
        .order_by(Message.created_at.asc())
        .all()
    )


def create_user_message(db: Session, conversation_id: int, content: str) -> Message:
    return MessageRepository(db).create(
        conversation_id=conversation_id,
        role="user",
        content=content,
    )


def create_agent_message(db: Session, conversation_id: int, content: str, agent_name: str) -> Message:
    return MessageRepository(db).create(
        conversation_id=conversation_id,
        role="agent",
        content=content,
        agent_name=agent_name,
    )
```

- [ ] **Step 3: Commit**

```bash
git add backend/app/services/
git commit -m "feat: task execution service and conversation service"
```

---

### Task 12: SSE 流式端点 + 对话/消息 API

**Files:**
- Create: `F:\知识问答库\platform\backend\app\api\conversations.py`
- Create: `F:\知识问答库\platform\backend\app\api\messages.py`
- Create: `F:\知识问答库\platform\backend\app\api\tasks.py`
- Create: `F:\知识问答库\platform\backend\app\api\sse.py`

- [ ] **Step 1: 创建 api/conversations.py**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.schemas.conversation import ConversationCreate, ConversationOut
from app.services.conversation import create_conversation, list_conversations, get_conversation, delete_conversation, list_messages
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
```

- [ ] **Step 2: 创建 api/messages.py**

```python
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.schemas.message import MessageCreate
from app.services.conversation import create_user_message, list_messages, create_agent_message
from app.services.task import execute_task
from app.schemas.task import TaskOut

router = APIRouter(tags=["messages"])


@router.post("/conversations/{conv_id}/messages")
def send_message(conv_id: int, body: MessageCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    user_msg = create_user_message(db, conv_id, content=body.content)

    background_tasks.add_task(execute_task, db, conv_id, body.content, [])

    return {
        "code": 0,
        "message": "success",
        "data": {"message_id": user_msg.id, "content": body.content},
    }


@router.get("/conversations/{conv_id}/messages")
def get_messages(conv_id: int, db: Session = Depends(get_db)):
    from app.schemas.message import MessageOut
    msgs = list_messages(db, conv_id)
    return {"code": 0, "message": "success", "data": [MessageOut.model_validate(m).model_dump() for m in msgs]}
```

- [ ] **Step 3: 创建 api/tasks.py**

```python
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
```

- [ ] **Step 4: 创建 api/sse.py — SSE 流式端点**

```python
import asyncio
import json

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse

from app.models.base import get_db
from app.services.task import execute_task, get_task
from app.services.conversation import create_agent_message

router = APIRouter(tags=["sse"])


@router.get("/conversations/{conv_id}/messages/stream")
async def stream_task(conv_id: int, request: Request, content: str = "", db: Session = Depends(get_db)):
    async def event_generator():
        # 先保存用户消息
        from app.services.conversation import create_user_message
        create_user_message(db, conv_id, content=content)

        # 同步执行编排（用 asyncio.to_thread 避免阻塞事件循环）
        task = await asyncio.to_thread(execute_task, db, conv_id, content, [])

        if task.status == "failed":
            yield {"event": "task_error", "data": json.dumps({"error": task.error_log}, ensure_ascii=False)}
            return

        steps = task.sub_tasks.get("sub_tasks", []) if task.sub_tasks else []
        yield {"event": "task_start", "data": json.dumps({"task_id": task.id, "sub_tasks": steps}, ensure_ascii=False)}

        # 模拟步骤推送（实际流式需要改 orchestrator 为生成器）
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

    return EventSourceResponse(event_generator())
```

> **注意:** 需要在 pyproject.toml 添加 `sse-starlette>=2.0.0` 依赖

- [ ] **Step 5: 注册所有路由到 main.py**

```python
from app.api.conversations import router as conversations_router
from app.api.messages import router as messages_router
from app.api.tasks import router as tasks_router
from app.api.sse import router as sse_router

app.include_router(conversations_router, prefix="/api/v1")
app.include_router(messages_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")
app.include_router(sse_router, prefix="/api/v1")
```

- [ ] **Step 6: Commit**

```bash
git add backend/app/api/
git commit -m "feat: conversation, message, task APIs with SSE streaming endpoint"
```

---

## 模块三：前端 (Task 13-20)

### Task 13: 前端项目初始化 + TypeScript 类型

**Files:**
- Create: `F:\知识问答库\platform\frontend\package.json`
- Create: `F:\知识问答库\platform\frontend\vite.config.ts`
- Create: `F:\知识问答库\platform\frontend\tsconfig.json`
- Create: `F:\知识问答库\platform\frontend\tsconfig.node.json`
- Create: `F:\知识问答库\platform\frontend\index.html`
- Create: `F:\知识问答库\platform\frontend\src\types\index.ts`
- Create: `F:\知识问答库\platform\frontend\src\vite-env.d.ts`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "agent-platform-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "antd": "^5.22.0",
    "@ant-design/icons": "^5.5.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "react-router-dom": "^6.28.0",
    "zustand": "^5.0.0",
    "axios": "^1.7.0",
    "react-markdown": "^9.0.0"
  },
  "devDependencies": {
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.0",
    "typescript": "^5.6.0",
    "vite": "^6.0.0"
  }
}
```

- [ ] **Step 2: 创建 vite.config.ts**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
```

- [ ] **Step 3: 创建 tsconfig.json**

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": false,
    "noUnusedParameters": false,
    "noFallthroughCasesInSwitch": true,
    "paths": { "@/*": ["./src/*"] }
  },
  "include": ["src"]
}
```

- [ ] **Step 4: 创建 index.html**

```html
<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>多模态智能体协助平台</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

- [ ] **Step 5: 创建 src/types/index.ts**

```typescript
export interface Conversation {
  id: number;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Attachment {
  id: number;
  filename: string;
  mime_type: string;
  size: number;
  content_preview?: string;
  created_at: string;
}

export interface Message {
  id: number;
  conversation_id: number;
  role: 'user' | 'agent';
  content: string;
  agent_name?: string;
  tool_calls?: Record<string, unknown>;
  attachments: Attachment[];
  created_at: string;
}

export interface SubTask {
  agent: string;
  description: string;
}

export interface Task {
  id: number;
  conversation_id: number;
  status: 'pending' | 'running' | 'done' | 'failed';
  sub_tasks?: { sub_tasks: SubTask[] };
  result?: string;
  error_log?: string;
  started_at?: string;
  completed_at?: string;
  created_at: string;
}

export interface SSEEvent {
  event: string;
  data: string;
}

export interface UploadedFile {
  filename: string;
  stored_name: string;
  file_path: string;
  mime_type: string;
  size: number;
  content_preview?: string;
}

export interface APIResponse<T = unknown> {
  code: number;
  message: string;
  data: T;
}
```

- [ ] **Step 6: 安装依赖并验证**

```bash
cd F:/知识问答库/platform/frontend
npm install
npm run dev
```

- [ ] **Step 7: Commit**

```bash
git add frontend/
git commit -m "feat: frontend project init with Vite + React + TypeScript"
```

---

### Task 14: API 客户端 + SSE Hook

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\api\client.ts`
- Create: `F:\知识问答库\platform\frontend\src\api\sse.ts`

- [ ] **Step 1: 创建 api/client.ts**

```typescript
import axios from 'axios';
import type { APIResponse, Conversation, Message, Task, UploadedFile } from '@/types';

const api = axios.create({ baseURL: '/api/v1' });

export async function createConversation(title = '新对话'): Promise<Conversation> {
  const res = await api.post<APIResponse<Conversation>>('/conversations', { title });
  return res.data.data;
}

export async function listConversations(): Promise<Conversation[]> {
  const res = await api.get<APIResponse<Conversation[]>>('/conversations');
  return res.data.data;
}

export async function getConversation(id: number): Promise<Conversation & { messages: Message[] }> {
  const res = await api.get<APIResponse<Conversation & { messages: Message[] }>>(`/conversations/${id}`);
  return res.data.data;
}

export async function deleteConversation(id: number): Promise<void> {
  await api.delete(`/conversations/${id}`);
}

export async function sendMessage(convId: number, content: string): Promise<{ message_id: number }> {
  const res = await api.post<APIResponse<{ message_id: number }>>(`/conversations/${convId}/messages`, { content });
  return res.data.data;
}

export async function getMessages(convId: number): Promise<Message[]> {
  const res = await api.get<APIResponse<Message[]>>(`/conversations/${convId}/messages`);
  return res.data.data;
}

export async function getTask(convId: number, taskId: number): Promise<Task | null> {
  const res = await api.get<APIResponse<Task>>(`/conversations/${convId}/tasks/${taskId}`);
  return res.data.data;
}

export async function uploadFile(file: File): Promise<UploadedFile> {
  const form = new FormData();
  form.append('file', file);
  const res = await api.post<APIResponse<UploadedFile>>('/files/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return res.data.data;
}
```

- [ ] **Step 2: 创建 api/sse.ts**

```typescript
import type { SSEEvent } from '@/types';

export function subscribeTaskStream(
  convId: number,
  content: string,
  onEvent: (event: SSEEvent) => void,
  onError?: (err: Event) => void,
  onComplete?: () => void
): EventSource {
  const url = `/api/v1/conversations/${convId}/messages/stream?content=${encodeURIComponent(content)}`;
  const es = new EventSource(url);

  const eventTypes = ['task_start', 'step_start', 'step_chunk', 'step_result', 'task_done', 'task_error'];

  eventTypes.forEach((type) => {
    es.addEventListener(type, (e: MessageEvent) => {
      onEvent({ event: type, data: e.data });
    });
  });

  es.onerror = (err) => {
    onError?.(err);
    es.close();
  };

  // Close on task_done or task_error
  es.addEventListener('task_done', () => es.close());
  es.addEventListener('task_error', () => es.close());

  return es;
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/
git commit -m "feat: API client and SSE hook"
```

---

### Task 15: Zustand 状态管理

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\stores\chat.ts`

- [ ] **Step 1: 创建 stores/chat.ts**

```typescript
import { create } from 'zustand';
import type { Conversation, Message, Task, SubTask, SSEEvent } from '@/types';

interface ChatState {
  conversations: Conversation[];
  currentConvId: number | null;
  messages: Message[];
  loading: boolean;
  currentTask: Task | null;
  executionSteps: { agent: string; description: string; status: string }[];

  setConversations: (list: Conversation[]) => void;
  setCurrentConvId: (id: number | null) => void;
  setMessages: (msgs: Message[]) => void;
  addMessage: (msg: Message) => void;
  setLoading: (v: boolean) => void;
  setCurrentTask: (t: Task | null) => void;
  addExecutionStep: (step: { agent: string; description: string; status: string }) => void;
  updateStepStatus: (agent: string, status: string) => void;
  handleSSEEvent: (evt: SSEEvent) => void;
  resetExecution: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  currentConvId: null,
  messages: [],
  loading: false,
  currentTask: null,
  executionSteps: [],

  setConversations: (list) => set({ conversations: list }),
  setCurrentConvId: (id) => set({ currentConvId: id }),
  setMessages: (msgs) => set({ messages: msgs }),
  addMessage: (msg) => set((s) => ({ messages: [...s.messages, msg] })),
  setLoading: (v) => set({ loading: v }),
  setCurrentTask: (t) => set({ currentTask: t }),

  addExecutionStep: (step) =>
    set((s) => ({ executionSteps: [...s.executionSteps, step] })),

  updateStepStatus: (agent, status) =>
    set((s) => ({
      executionSteps: s.executionSteps.map((st) =>
        st.agent === agent ? { ...st, status } : st
      ),
    })),

  resetExecution: () => set({ executionSteps: [], currentTask: null }),

  handleSSEEvent: (evt) => {
    const data = JSON.parse(evt.data);
    switch (evt.event) {
      case 'task_start':
        get().resetExecution();
        const subTasks = data.sub_tasks as SubTask[];
        subTasks.forEach((st) =>
          get().addExecutionStep({ agent: st.agent, description: st.description, status: 'pending' })
        );
        break;
      case 'step_start':
        get().updateStepStatus(data.agent, 'running');
        break;
      case 'step_result':
        get().updateStepStatus(data.agent, 'done');
        break;
      case 'task_done':
        get().addMessage({
          id: Date.now(),
          conversation_id: get().currentConvId!,
          role: 'agent',
          content: data.summary,
          agent_name: 'orchestrator',
          attachments: [],
          created_at: new Date().toISOString(),
        });
        break;
      case 'task_error':
        get().addMessage({
          id: Date.now(),
          conversation_id: get().currentConvId!,
          role: 'agent',
          content: `执行出错: ${data.error}`,
          agent_name: 'system',
          attachments: [],
          created_at: new Date().toISOString(),
        });
        break;
    }
  },
}));
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/stores/
git commit -m "feat: Zustand chat store with SSE event handling"
```

---

### Task 16: 基础组件（MessageBubble + AgentProgress）

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\components\MessageBubble.tsx`
- Create: `F:\知识问答库\platform\frontend\src\components\AgentProgress.tsx`

- [ ] **Step 1: 创建 components/MessageBubble.tsx**

```tsx
import { Avatar, Card, Tag } from 'antd';
import { UserOutlined, RobotOutlined } from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import type { Message } from '@/types';

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === 'user';

  return (
    <div style={{ display: 'flex', gap: 12, marginBottom: 16, flexDirection: isUser ? 'row-reverse' : 'row' }}>
      <Avatar icon={isUser ? <UserOutlined /> : <RobotOutlined />} style={{ background: isUser ? '#1677ff' : '#52c41a' }} />
      <Card
        size="small"
        title={
          message.agent_name ? (
            <Tag color="blue">{message.agent_name}</Tag>
          ) : isUser ? '你' : '智能体'
        }
        style={{ maxWidth: '75%' }}
      >
        <ReactMarkdown>{message.content}</ReactMarkdown>
      </Card>
    </div>
  );
}
```

- [ ] **Step 2: 创建 components/AgentProgress.tsx**

```tsx
import { Steps, Card } from 'antd';
import { LoadingOutlined, CheckCircleOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { useChatStore } from '@/stores/chat';

export default function AgentProgress() {
  const steps = useChatStore((s) => s.executionSteps);

  if (steps.length === 0) return null;

  const items = steps.map((s) => ({
    title: s.agent,
    description: s.description,
    icon:
      s.status === 'done' ? <CheckCircleOutlined style={{ color: '#52c41a' }} /> :
      s.status === 'running' ? <LoadingOutlined style={{ color: '#1677ff' }} /> :
      <ClockCircleOutlined />,
  }));

  return (
    <Card size="small" title="任务执行中" style={{ margin: '12px 0' }}>
      <Steps direction="vertical" size="small" current={steps.filter((s) => s.status === 'done').length} items={items} />
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/components/MessageBubble.tsx frontend/src/components/AgentProgress.tsx
git commit -m "feat: MessageBubble and AgentProgress components"
```

---

### Task 17: 文件上传组件

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\components\FileUpload.tsx`

- [ ] **Step 1: 创建 components/FileUpload.tsx**

```tsx
import { useState } from 'react';
import { Upload, message, List, Button, Tag } from 'antd';
import { InboxOutlined, FilePdfOutlined, FileImageOutlined, FileExcelOutlined } from '@ant-design/icons';
import { uploadFile } from '@/api/client';
import type { UploadedFile } from '@/types';

const { Dragger } = Upload;

interface Props {
  files: UploadedFile[];
  onChange: (files: UploadedFile[]) => void;
}

function getIcon(mime: string) {
  if (mime.startsWith('image/')) return <FileImageOutlined />;
  if (mime.includes('pdf')) return <FilePdfOutlined />;
  if (mime.includes('excel') || mime.includes('sheet')) return <FileExcelOutlined />;
  return <InboxOutlined />;
}

export default function FileUpload({ files, onChange }: Props) {
  const [uploading, setUploading] = useState(false);

  const handleUpload = async (file: File) => {
    setUploading(true);
    try {
      const result = await uploadFile(file);
      onChange([...files, result]);
      message.success(`${file.name} 上传成功`);
    } catch {
      message.error(`${file.name} 上传失败`);
    } finally {
      setUploading(false);
    }
    return false; // 阻止默认上传
  };

  return (
    <div>
      <Dragger
        multiple
        showUploadList={false}
        beforeUpload={handleUpload}
        disabled={uploading}
        accept=".pdf,.xlsx,.xls,.jpg,.jpeg,.png,.gif,.webp"
      >
        <p className="ant-upload-drag-icon"><InboxOutlined /></p>
        <p className="ant-upload-text">点击或拖拽文件到此处上传</p>
        <p className="ant-upload-hint">支持 PDF、Excel、图片</p>
      </Dragger>

      {files.length > 0 && (
        <List
          style={{ marginTop: 12 }}
          size="small"
          dataSource={files}
          renderItem={(f) => (
            <List.Item
              actions={[
                <Button
                  type="link"
                  danger
                  size="small"
                  onClick={() => onChange(files.filter((x) => x.stored_name !== f.stored_name))}
                >
                  移除
                </Button>,
              ]}
            >
              {getIcon(f.mime_type)}
              <span style={{ marginLeft: 8 }}>{f.filename}</span>
              <Tag style={{ marginLeft: 8 }}>{(f.size / 1024).toFixed(0)} KB</Tag>
            </List.Item>
          )}
        />
      )}
    </div>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/components/FileUpload.tsx
git commit -m "feat: file upload component with drag-and-drop"
```

---

### Task 18: 聊天页面 (核心页面)

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\pages\Chat.tsx`

- [ ] **Step 1: 创建 pages/Chat.tsx**

```tsx
import { useEffect, useRef, useState } from 'react';
import { useParams } from 'react-router-dom';
import { Input, Button, Space, Typography } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import { useChatStore } from '@/stores/chat';
import { getConversation, sendMessage } from '@/api/client';
import { subscribeTaskStream } from '@/api/sse';
import MessageBubble from '@/components/MessageBubble';
import AgentProgress from '@/components/AgentProgress';
import FileUpload from '@/components/FileUpload';
import type { UploadedFile } from '@/types';

export default function ChatPage() {
  const { id } = useParams<{ id: string }>();
  const convId = Number(id);
  const [inputText, setInputText] = useState('');
  const [files, setFiles] = useState<UploadedFile[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const {
    messages,
    loading,
    setMessages,
    setLoading,
    setCurrentConvId,
    handleSSEEvent,
    resetExecution,
  } = useChatStore();

  useEffect(() => {
    if (convId) {
      setCurrentConvId(convId);
      resetExecution();
      getConversation(convId).then((conv) => setMessages(conv.messages || []));
    }
  }, [convId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = () => {
    if (!inputText.trim() || !convId) return;
    setLoading(true);

    // 添加用户消息到本地
    const userMsg = {
      id: Date.now(),
      conversation_id: convId,
      role: 'user' as const,
      content: inputText,
      attachments: [],
      created_at: new Date().toISOString(),
    };
    useChatStore.getState().addMessage(userMsg);

    // 通过 SSE 发送
    const es = subscribeTaskStream(
      convId,
      inputText,
      (evt) => handleSSEEvent(evt),
      () => setLoading(false),
      () => setLoading(false)
    );

    setInputText('');
    setFiles([]);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', padding: 16 }}>
      <Typography.Title level={4} style={{ margin: 0, padding: '8px 0' }}>
        多模态智能体协助平台
      </Typography.Title>

      <div style={{ flex: 1, overflow: 'auto', padding: '16px 0' }}>
        {messages.map((m) => (
          <MessageBubble key={m.id} message={m} />
        ))}
        <AgentProgress />
        <div ref={messagesEndRef} />
      </div>

      <div style={{ padding: '12px 0', borderTop: '1px solid #f0f0f0' }}>
        <FileUpload files={files} onChange={setFiles} />

        <Space.Compact style={{ width: '100%', marginTop: 12 }}>
          <Input.TextArea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onPressEnter={(e) => {
              if (!e.shiftKey) { e.preventDefault(); handleSend(); }
            }}
            placeholder="输入任务描述... (Enter 发送，Shift+Enter 换行)"
            autoSize={{ minRows: 1, maxRows: 4 }}
            disabled={loading}
          />
          <Button type="primary" icon={<SendOutlined />} onClick={handleSend} loading={loading}>
            发送
          </Button>
        </Space.Compact>
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/pages/Chat.tsx
git commit -m "feat: chat page with SSE streaming and file upload"
```

---

### Task 19: 首页 + 路由 + 入口文件

**Files:**
- Create: `F:\知识问答库\platform\frontend\src\pages\Home.tsx`
- Create: `F:\知识问答库\platform\frontend\src\App.tsx`
- Create: `F:\知识问答库\platform\frontend\src\App.css`
- Create: `F:\知识问答库\platform\frontend\src\main.tsx`

- [ ] **Step 1: 创建 pages/Home.tsx**

```tsx
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { List, Button, Popconfirm, Typography, Empty } from 'antd';
import { PlusOutlined, MessageOutlined, DeleteOutlined } from '@ant-design/icons';
import { createConversation, listConversations, deleteConversation } from '@/api/client';
import { useChatStore } from '@/stores/chat';
import type { Conversation } from '@/types';

export default function HomePage() {
  const [list, setList] = useState<Conversation[]>([]);
  const conversations = useChatStore((s) => s.conversations);
  const setConversations = useChatStore((s) => s.setConversations);
  const navigate = useNavigate();

  useEffect(() => {
    listConversations().then((data) => {
      setList(data);
      setConversations(data);
    });
  }, []);

  const handleCreate = async () => {
    const conv = await createConversation();
    setList((prev) => [conv, ...prev]);
    navigate(`/chat/${conv.id}`);
  };

  const handleDelete = async (id: number) => {
    await deleteConversation(id);
    setList((prev) => prev.filter((c) => c.id !== id));
  };

  return (
    <div style={{ maxWidth: 700, margin: '60px auto', padding: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Typography.Title level={3} style={{ margin: 0 }}>对话列表</Typography.Title>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建对话
        </Button>
      </div>

      {list.length === 0 ? (
        <Empty description="暂无对话，点击上方按钮创建" />
      ) : (
        <List
          dataSource={list}
          renderItem={(item) => (
            <List.Item
              actions={[
                <Button
                  type="link"
                  icon={<MessageOutlined />}
                  onClick={() => navigate(`/chat/${item.id}`)}
                >
                  进入
                </Button>,
                <Popconfirm title="确定删除此对话?" onConfirm={() => handleDelete(item.id)}>
                  <Button type="link" danger icon={<DeleteOutlined />}>删除</Button>
                </Popconfirm>,
              ]}
            >
              <List.Item.Meta
                title={item.title}
                description={new Date(item.created_at).toLocaleString('zh-CN')}
              />
            </List.Item>
          )}
        />
      )}
    </div>
  );
}
```

- [ ] **Step 2: 创建 App.tsx**

```tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import HomePage from './pages/Home';
import ChatPage from './pages/Chat';

export default function App() {
  return (
    <ConfigProvider locale={zhCN}>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/chat/:id" element={<ChatPage />} />
        </Routes>
      </BrowserRouter>
    </ConfigProvider>
  );
}
```

- [ ] **Step 3: 创建 main.tsx**

```tsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App';
import './App.css';

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

- [ ] **Step 4: 创建 App.css**

```css
* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: #f5f5f5;
}

#root {
  min-height: 100vh;
}
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/pages/Home.tsx frontend/src/App.tsx frontend/src/main.tsx frontend/src/App.css
git commit -m "feat: home page, routing, and app entry point"
```

---

## 模块四：联调 & 测试 & 部署 (Task 20-22)

### Task 20: 后端测试

**Files:**
- Create: `F:\知识问答库\platform\backend\tests\__init__.py`
- Create: `F:\知识问答库\platform\backend\tests\conftest.py`
- Create: `F:\知识问答库\platform\backend\tests\test_conversations.py`

- [ ] **Step 1: 创建 tests/conftest.py**

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.base import Base, get_db
from app.main import app

TEST_DB = "sqlite:///./test.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestingSession = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)
```

- [ ] **Step 2: 创建 tests/test_conversations.py**

```python
def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_conversation(client):
    resp = client.post("/api/v1/conversations", json={"title": "测试对话"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == 0
    assert data["data"]["title"] == "测试对话"
    assert "id" in data["data"]


def test_list_conversations(client):
    client.post("/api/v1/conversations", json={"title": "A"})
    client.post("/api/v1/conversations", json={"title": "B"})
    resp = client.get("/api/v1/conversations")
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2


def test_delete_conversation(client):
    resp = client.post("/api/v1/conversations", json={"title": "待删除"})
    conv_id = resp.json()["data"]["id"]
    resp = client.delete(f"/api/v1/conversations/{conv_id}")
    assert resp.json()["code"] == 0

    resp = client.get(f"/api/v1/conversations/{conv_id}")
    assert resp.json()["code"] == -1


def test_send_message(client):
    conv = client.post("/api/v1/conversations", json={"title": "消息测试"})
    conv_id = conv.json()["data"]["id"]

    resp = client.post(f"/api/v1/conversations/{conv_id}/messages", json={"content": "你好"})
    assert resp.status_code == 200
    assert resp.json()["data"]["content"] == "你好"


def test_file_upload(client):
    resp = client.post(
        "/api/v1/files/upload",
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["filename"] == "test.txt"
    assert data["size"] == 11
```

- [ ] **Step 3: 运行测试**

```bash
cd F:/知识问答库/platform/backend
pip install -e ".[dev]"
pytest tests/ -v
```

- [ ] **Step 4: Commit**

```bash
git add backend/tests/
git commit -m "test: API integration tests for conversations and files"
```

---

### Task 21: Docker Compose 最终验证

- [ ] **Step 1: 确保所有依赖完整**

在 `pyproject.toml` 的 dependencies 中确认包含 `sse-starlette>=2.0.0`

- [ ] **Step 2: 添加 .env 文件**

```bash
cp .env.example .env
# 编辑 .env，填入真实的 DEEPSEEK_API_KEY
```

- [ ] **Step 3: 测试 Docker 启动**

```bash
cd F:/知识问答库/platform
docker compose up --build -d
# 访问 http://localhost:5173
```

- [ ] **Step 4: Commit**

```bash
git add .env.example
git commit -m "chore: finalize docker-compose and env configuration"
```

---

### Task 22: README 完善 + 最终整理

- [ ] **Step 1: 最终 README.md**

```markdown
# 多模态智能体协助平台

面向企业团队的多模态 AI Agent 协作平台。用户提交文字 + 文件，多个 AI Agent 自动分工协作，流式返回结果。

## 技术栈

- **后端:** Python FastAPI + LangGraph + SQLAlchemy
- **前端:** React 18 + TypeScript + Ant Design + Zustand
- **AI:** DeepSeek V4 Pro
- **部署:** Docker Compose

## 快速开始

### 1. 配置

```bash
cp .env.example .env
# 编辑 .env，填入 DEEPSEEK_API_KEY
```

### 2. 启动

```bash
docker compose up -d
```

- 前端: http://localhost:5173
- 后端 API 文档: http://localhost:8000/docs

### 3. 本地开发

```bash
# 后端
cd backend && pip install -e ".[dev]" && uvicorn app.main:app --reload

# 前端
cd frontend && npm install && npm run dev
```

## 项目结构

```
platform/
├── backend/
│   ├── app/
│   │   ├── api/          # REST + SSE 接口
│   │   ├── services/     # 应用服务层
│   │   ├── engine/       # Agent 编排引擎 (LangGraph)
│   │   ├── models/       # SQLAlchemy 数据模型
│   │   ├── repositories/ # 数据访问抽象
│   │   ├── schemas/      # Pydantic 模型
│   │   └── middleware/   # 日志/错误处理
│   └── tests/
├── frontend/
│   └── src/
│       ├── api/          # API + SSE 封装
│       ├── pages/        # Home / Chat
│       ├── components/   # UI 组件
│       └── stores/       # Zustand 状态
├── docker-compose.yml
└── Dockerfile
```

## 核心特性

- **Agent 自动编排:** LangGraph 驱动的状态机，根据任务内容自动分配 Agent
- **三种专业 Agent:** 文档分析、视觉理解、综合汇总
- **流式实时响应:** SSE 推送 Agent 执行进度和结果
- **多模态支持:** 文本 + PDF + Excel + 图片
- **Clean Architecture:** 分层清晰，Repository 模式抽象存储
```

- [ ] **Step 2: 最终 Commit**

```bash
git add README.md
git commit -m "docs: complete README with setup instructions"
```

- [ ] **Step 3: 查看整体状态**

```bash
git log --oneline
```

---

## 附录：快速启动检查清单

- [ ] `.env` 文件已配置 DEEPSEEK_API_KEY
- [ ] `docker compose up` 后端无报错
- [ ] `docker compose up` 前端无报错
- [ ] 访问 http://localhost:5173 能看到首页
- [ ] 创建新对话 → 发送消息 → 能看到 SSE 流式响应
- [ ] 上传 PDF 文件能正常提取文字
- [ ] 上传图片能正常处理
- [ ] `pytest backend/tests/ -v` 全部通过
