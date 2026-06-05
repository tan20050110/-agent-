import json
from typing import TypedDict
from langgraph.graph import StateGraph, END

from app.engine.llm import chat_sync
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


def plan_task(state: AgentState) -> AgentState:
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


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("plan", plan_task)
    graph.add_node("doc_agent", run_document_agent)
    graph.add_node("vision_agent", run_vision_agent)
    graph.add_node("synthesize", synthesize)

    graph.set_entry_point("plan")

    def route_after_plan(state: AgentState) -> list[str]:
        tasks = [t["agent"] for t in state["plan"]["sub_tasks"]]
        targets = []
        if "document" in tasks or "doc" in tasks:
            targets.append("doc_agent")
        if "vision" in tasks:
            targets.append("vision_agent")
        return targets if targets else ["synthesize"]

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
    return app.invoke(initial_state)
