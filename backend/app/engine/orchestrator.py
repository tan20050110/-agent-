import json
from typing import TypedDict
from langgraph.graph import StateGraph, END

from app.config import settings
from app.engine.llm import chat_sync
from app.engine.agents.document import DocumentAgent
from app.engine.agents.vision import VisionAgent
from app.engine.agents.general import GeneralAgent
from app.engine.agents.base import AgentInput


class AgentState(TypedDict):
    user_text: str
    files: list[dict]
    agent_results: dict          # agent_name → result_content
    current_agent: str
    final_result: str
    iteration: int
    steps: list[dict]


# Agent 能力描述（供 Supervisor 参考）
AGENT_CAPABILITIES = """
## 可用 Agent
1. **doc_agent** — 文档分析专家
   - 工具: extract_pdf(提取PDF文本), extract_excel(提取Excel表格), search_content(文件内搜索)
   - 适用: 用户上传了PDF/Excel/文档文件，需要读取并分析文件内容
2. **vision_agent** — 图像分析助手
   - 工具: get_image_info(图片元信息), try_ocr(文字提取)
   - 适用: 用户上传了图片，需要分析图片
3. **general_agent** — 综合分析师
   - 能力: 回答通用问题、整合其他Agent的分析结论、撰写最终报告
   - 适用: 无文件任务、或需要将多个Agent结果综合为最终答案
"""


def supervisor(state: AgentState) -> AgentState:
    """Supervisor Agent: 分析当前状态，动态决定下一步调用哪个 Agent。

    使用 LLM 自主决策（这才是多Agent的核心），但由硬限制兜底防止死循环。
    """
    called = list(state["agent_results"].keys())
    has_files = len(state["files"]) > 0

    # 硬限制：每个 Agent 最多调用 1 次
    available = ["general_agent", "FINISH"]
    if has_files and "doc_agent" not in called:
        available.insert(0, "doc_agent")
    if has_files and "vision_agent" not in called:
        available.insert(1, "vision_agent") if "doc_agent" in available else available.append("vision_agent")

    # 如果还没调用过 general_agent，在 FINISH 前必须先综合
    if "general_agent" not in called:
        available = [a for a in available if a != "FINISH"]

    if len(available) == 1:
        # 只有一个选项，直接决定
        decision = available[0]
    else:
        # LLM 动态决策
        results_summary = "\n".join(
            f"[{name}]: {content[:200]}..." if len(content) > 200 else f"[{name}]: {content}"
            for name, content in state["agent_results"].items()
        ) if state["agent_results"] else "（尚无分析结果）"

        file_info = json.dumps(
            [{"filename": f["filename"], "mime_type": f.get("mime_type", "")} for f in state["files"]],
            ensure_ascii=False,
        )

        prompt = f"""你是多Agent系统的调度主管。

{AGENT_CAPABILITIES}

## 当前可选操作: {", ".join(available)}

## 用户任务
"{state['user_text']}"

## 涉及文件
{file_info}

## 已完成的分析
{results_summary}

## 决策规则
- 如果用户上传了文件且 doc_agent 未分析 → 优先调用 doc_agent
- 如果有分析结果但还没综合 → 调用 general_agent 综合
- general_agent 已给出回答 → FINISH
- 其他情况 → FINISH

只回复一个词: {"/".join(available)}"""

        decision = chat_sync(
            [{"role": "user", "content": prompt}],
            model=settings.supervisor_model,
            temperature=0.1,  # 极低温度保证决策准确
        ).strip()

        # 安全兜底：LLM 返回无效值或重复调用
        if decision not in available:
            decision = available[0]

    state["current_agent"] = decision
    state["iteration"] += 1
    state["steps"].append({
        "event": "supervisor_decision",
        "data": {"next": decision, "available": available},
    })

    return state


def run_doc_agent(state: AgentState) -> AgentState:
    agent = DocumentAgent()
    output = agent.run(
        AgentInput(
            text=state["user_text"],
            files=state["files"],
            context="请调用工具读取文件内容，然后进行全面深入的文档分析。",
        ),
        model=settings.document_model,
        temperature=settings.document_temperature,
    )
    state["agent_results"]["doc_agent"] = output.content
    state["steps"].append({
        "event": "step_result",
        "data": {"agent": "doc_agent", "result": output.content[:300]},
    })
    return state


def run_vision_agent(state: AgentState) -> AgentState:
    agent = VisionAgent()
    output = agent.run(
        AgentInput(text=state["user_text"], files=state["files"]),
        model=settings.vision_model,
        temperature=settings.vision_temperature,
    )
    state["agent_results"]["vision_agent"] = output.content
    state["steps"].append({
        "event": "step_result",
        "data": {"agent": "vision_agent", "result": output.content[:300]},
    })
    return state


def run_general_agent(state: AgentState) -> AgentState:
    agent = GeneralAgent()
    context_parts = [f"用户问题: {state['user_text']}"]
    for name, result in state["agent_results"].items():
        context_parts.append(f"\n[{name} 分析结果]\n{result}")
    context = "\n\n".join(context_parts)

    output = agent.run(
        AgentInput(text=state["user_text"], context=context),
        model=settings.general_model,
        temperature=settings.general_temperature,
    )
    state["agent_results"]["general_agent"] = output.content
    state["final_result"] = output.content
    state["steps"].append({
        "event": "step_result",
        "data": {"agent": "general_agent", "result": output.content[:300]},
    })
    return state


def route_after_supervisor(state: AgentState) -> str:
    """路由: supervisor 决策 → 具体 Agent 或 END"""
    if state["iteration"] >= 5:
        return "FINISH"
    return state["current_agent"] if state["current_agent"] in ("doc_agent", "vision_agent", "general_agent") else "FINISH"


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("supervisor", supervisor)
    graph.add_node("doc_agent", run_doc_agent)
    graph.add_node("vision_agent", run_vision_agent)
    graph.add_node("general_agent", run_general_agent)

    graph.set_entry_point("supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {
            "doc_agent": "doc_agent",
            "vision_agent": "vision_agent",
            "general_agent": "general_agent",
            "FINISH": END,
        },
    )

    # 每个 Agent 执行完 → 回到 supervisor 继续决策
    graph.add_edge("doc_agent", "supervisor")
    graph.add_edge("vision_agent", "supervisor")
    graph.add_edge("general_agent", "supervisor")

    return graph.compile()


def run_orchestrator(text: str, files: list[dict]) -> AgentState:
    app = build_graph()
    initial_state: AgentState = {
        "user_text": text,
        "files": files,
        "agent_results": {},
        "current_agent": "",
        "final_result": "",
        "iteration": 0,
        "steps": [],
    }
    return app.invoke(initial_state)
