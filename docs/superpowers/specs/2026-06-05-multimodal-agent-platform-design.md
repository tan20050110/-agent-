# 多模态智能体协助平台 — 设计文档

> 2026-06-05 | 目标周期: 1 个月 | 面向: 实习生求职

## 一、项目定位

面向企业团队的多模态智能体协作平台。用户在一个对话中提交文字 + 文件（图片/PDF/Excel），后台多个 AI Agent 自动拆解任务、分工协作，最终汇总结论流式推回前端。

**核心卖点（面试）：** Agent 编排引擎 + 流式响应 + Clean Architecture 分层。

---

## 二、技术栈

| 层 | 选型 | 理由 |
|---|---|---|
| 后端框架 | Python FastAPI | 异步高性能，AI 生态第一选 |
| 前端框架 | React 18 + TypeScript + Vite | 招聘需求最大 |
| UI 组件库 | Ant Design 5 | 企业级，开箱即用 |
| 状态管理 | Zustand | 轻量，比 Redux 更适合项目规模 |
| Agent 编排 | LangGraph | StateGraph 状态机，天然支持多 Agent 协作 |
| LLM | DeepSeek V4 Pro API | 多模态，用户已有 |
| 数据库 | SQLite（开发）→ PostgreSQL（生产） | Repository 模式抽象，切换改一行配置 |
| 异步任务 | FastAPI BackgroundTasks（当前）→ Celery | 留扩展接口 |
| 实时通信 | SSE (Server-Sent Events) | 比 WebSocket 更轻量，单向推送够用 |
| 容器化 | Docker + docker-compose | 环境一致性 |
| 文件处理 | PyPDF2 / openpyxl / Pillow | 预处理提取文本 |

---

## 三、架构分层

```
┌─────────────────────────────────┐
│  React 前端 (Ant Design + Zustand) │
├─────────────────────────────────┤
│  FastAPI 接口层 (REST + SSE)       │  ← 统一响应格式、错误处理、耗时日志
├─────────────────────────────────┤
│  应用服务层 (薄层编排)               │  ← ConversationService / TaskService / FileService
├─────────────────────────────────┤
│  Agent 编排引擎 (LangGraph)        │  ← 核心亮点：Orchestrator + 3个专业Agent
├─────────────────────────────────┤
│  基础设施层                         │  ← Repository 模式 → SQLite/MinIO
└─────────────────────────────────┘
```

---

## 四、核心流程

```
用户发消息(text + files) → 文件预处理(PDF提取/图片编码/Excel转CSV)
    → Orchestrator 调用 DeepSeek 分析意图，拆解子任务
    → 子任务并行/串行分发到专业 Agent
    → 各 Agent 调用 DeepSeek（不同 System Prompt + 输入）
    → 通用 Agent 汇总结果
    → SSE 流式推送最终回复
```

**三个 Agent：**

| Agent | System Prompt 角色 | 输入处理 |
|---|---|---|
| 文档分析 Agent | 专业文档分析师 | PDF/Excel 预处理后的文本 |
| 视觉理解 Agent | 专业图像分析师 | 图片 base64 原样传入 |
| 通用/汇总 Agent | 综合分析师 | 前几个 Agent 的输出 |

---

## 五、数据模型

```
User (id, username, password_hash, created_at)
    │
    └── Conversation (id, title, user_id, created_at, updated_at)
            │
            ├── Message (id, conversation_id, role:user|agent, content, agent_name, tool_calls JSON, created_at)
            │       │
            │       └── Attachment (id, message_id, filename, file_path, mime_type, size, content_preview, created_at)
            │
            └── Task (id, conversation_id, status:pending|running|done|failed, sub_tasks JSON, result, error_log, started_at, completed_at)
```

---

## 六、API 设计

```
Base: /api/v1
统一响应: { code: 0, message: "success", data: {...} }

POST   /conversations              创建对话
GET    /conversations              对话列表
GET    /conversations/{id}         对话详情 + 消息列表
DELETE /conversations/{id}         删除对话

POST   /conversations/{id}/messages      发送消息(触发Agent编排)
GET    /conversations/{id}/messages      消息历史

POST   /files/upload                     上传文件
GET    /files/{id}/preview               文件预览

GET    /conversations/{id}/tasks/{tid}/stream    SSE 订阅执行进度
```

**SSE 事件流：**

| event | data | 说明 |
|---|---|---|
| task_start | {task_id, sub_tasks} | 任务分解完成 |
| step_start | {agent, description} | Agent 开始工作 |
| step_chunk | {agent, delta_text} | Agent 流式输出 |
| step_result | {agent, result} | Agent 完成 |
| task_done | {summary} | 全部完成 |
| task_error | {agent, error} | Agent 异常 |

---

## 七、项目结构

```
platform/
├── docker-compose.yml
├── Dockerfile
├── README.md
├── backend/
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/           # 接口层
│   │   ├── services/      # 应用服务层
│   │   ├── engine/        # Agent 编排引擎 (核心)
│   │   │   ├── orchestrator.py
│   │   │   ├── agents/
│   │   │   └── llm.py
│   │   ├── models/        # SQLAlchemy 模型
│   │   ├── repositories/  # 数据访问抽象
│   │   ├── schemas/       # Pydantic 模型
│   │   └── middleware/    # 日志/错误处理
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── vite.config.ts
│   ├── src/
│   │   ├── api/           # API + SSE 封装
│   │   ├── pages/         # Home / Chat
│   │   ├── components/    # MessageBubble / FileUpload / AgentProgress
│   │   ├── stores/        # Zustand 状态
│   │   └── types/         # TS 类型
│   └── tsconfig.json
```

---

## 八、不做的事情（面试坦诚说明）

- 不做 RBAC 权限系统 → 单用户场景不需要
- 不做软删除 → 开发阶段直接删除
- 不做分布式/高可用 → 当前是单机项目
- 不做消息队列 → BackgroundTasks 够用，留了 Celery 接口

---

## 九、里程碑

| 阶段 | 内容 | 时间 |
|---|---|---|
| 第1周 | 项目骨架 + FastAPI 基础接口 + DB + 文件上传 | 7天 |
| 第2周 | Agent 编排引擎 + LangGraph + SSE 流式 | 7天 |
| 第3周 | 前端页面 (对话列表 + 聊天界面 + 进度展示) | 7天 |
| 第4周 | 联调 + 测试 + Docker 部署 + 文档 | 7天 |
