# 多模态智能体协助平台

> Multi-Agent Collaborative Document Analysis Platform

一个基于 **Supervisor 模式多 Agent 协作** 的智能文档分析平台。上传 PDF/Excel/图片，由 Supervisor 动态调度 Document Agent、Vision Agent、General Agent 协同完成分析任务。

## 技术栈

| 层级 | 技术 |
|------|------|
| 框架 | FastAPI + React 18 + TypeScript |
| Agent 编排 | LangGraph (Supervisor 模式) |
| LLM | DeepSeek Chat API (OpenAI 兼容) |
| 工具调用 | Tool Calling (Function Calling) |
| 检索增强 | RAG (TF-IDF + 余弦相似度) |
| 数据库 | SQLAlchemy 2.0 + SQLite |
| 状态管理 | Zustand |
| UI | Ant Design 5 |
| 部署 | Docker Compose |

## 快速开始

### 1. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 填写你的 DEEPSEEK_API_KEY
```

### 2. 启动

```bash
docker compose up -d --build
```

### 3. 访问

- 前端: http://localhost:5173
- 后端 API: http://localhost:8000
- 健康检查: http://localhost:8000/health

## 项目架构

```
用户上传文件 + 输入问题
        │
        ▼
┌──────────────────────────────────┐
│        Supervisor Agent          │
│    (LLM 动态决策调用哪个Agent)     │
└──────────┬───────────────────────┘
           │
    ┌──────┼──────┐
    ▼      ▼      ▼
┌──────┐┌──────┐┌──────────┐
│ Doc  ││Vision││ General  │
│Agent ││Agent ││  Agent   │
│      ││      ││          │
│ PDF  ││ 图片 ││ 综合报告  │
│Excel ││ OCR  ││          │
│ RAG  ││      ││          │
└──┬───┘└──┬───┘└────┬─────┘
   │       │         │
   └───────┴─────────┘
           │
           ▼
      最终综合报告
```

## Agent 能力矩阵

| Agent | 工具集 | 温度 | 职责 |
|-------|--------|------|------|
| **Supervisor** | 无（纯决策） | 0.3 | 分析任务，动态路由 |
| **DocumentAgent** | extract_pdf / extract_excel / search_content / **search_knowledge (RAG)** | 0.5 | 文档读取与深度分析 |
| **VisionAgent** | get_image_info / try_ocr | 0.5 | 图片元数据提取 |
| **GeneralAgent** | 无（纯综合） | 0.7 | 整合多Agent结论，生成最终报告 |

## RAG 检索流程

```
PDF上传 → 文本提取 → 切片(800字/段) → TF-IDF向量化 → 存索引
                                                      ↓
用户提问 → 向量化 → 余弦相似度 → Top-K片段 → 增强LLM回答
```

## 防死循环机制

- 每个 Agent 最多被调用 **1 次**（硬限制）
- 总迭代最多 **5 轮**
- Supervisor 温度 0.3（极低，保证决策稳定）
- LLM 返回无效决策时 fallback 规则兜底

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/v1/conversations | 新建对话 |
| GET | /api/v1/conversations | 对话列表 |
| GET | /api/v1/conversations/:id | 对话详情+消息 |
| DELETE | /api/v1/conversations/:id | 删除对话 |
| POST | /api/v1/conversations/:id/messages | 发送消息(含文件) |
| POST | /api/v1/files/upload | 上传文件(自动RAG索引) |
| GET | /api/v1/conversations/:id/tasks/:tid | 查询任务状态 |
| GET | /api/v1/conversations/:id/tasks/:tid/stream | 轮询任务进度 |

## 项目结构

```
platform/
├── docker-compose.yml
├── Dockerfile
├── .env
├── backend/
│   └── app/
│       ├── main.py              # FastAPI 入口
│       ├── config.py            # 配置
│       ├── api/                 # 路由层
│       │   ├── conversations.py
│       │   ├── messages.py
│       │   ├── files.py         # 上传 + RAG 索引
│       │   └── tasks.py
│       ├── services/            # 业务逻辑
│       │   ├── file.py          # PDF/Excel 提取
│       │   ├── task.py          # 任务异步执行
│       │   └── rag.py           # RAG 检索
│       ├── engine/              # Agent 引擎
│       │   ├── llm.py           # LLM调用 + Tool Calling
│       │   ├── orchestrator.py  # LangGraph 编排
│       │   └── agents/
│       │       ├── base.py
│       │       ├── document.py  # 文档Agent (4工具)
│       │       ├── vision.py
│       │       └── general.py
│       ├── models/              # ORM 模型
│       ├── schemas/             # Pydantic
│       └── repositories/        # CRUD 封装
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Home.tsx         # 对话列表
│       │   └── Chat.tsx         # 聊天页
│       ├── components/
│       │   ├── MessageBubble.tsx
│       │   ├── AgentProgress.tsx # Agent步骤可视化
│       │   └── FileUpload.tsx
│       ├── stores/chat.ts       # Zustand
│       ├── api/
│       │   ├── client.ts        # Axios
│       │   └── sse.ts           # 轮询
│       └── types/index.ts
└── uploads/                     # 上传文件
```

## 开发指南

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

### 环境变量

```env
DEEPSEEK_API_KEY=sk-xxx          # DeepSeek API Key (必填)
DEEPSEEK_BASE_URL=https://api.deepseek.com
SUPERVISOR_MODEL=deepseek-chat
DOCUMENT_MODEL=deepseek-chat
GENERAL_MODEL=deepseek-chat
```

---

*Built with LangGraph + FastAPI + React*
