from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class AgentInput:
    text: str = ""
    files: list[dict] = field(default_factory=list)
    context: str = ""


@dataclass
class AgentOutput:
    agent_name: str
    content: str
    tool_calls: list[dict] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)


class BaseAgent(ABC):
    """真正的 Agent 基类：每个 Agent 有独立的 system prompt 和工具集。

    子类需要实现:
    - name: Agent 名称
    - system_prompt: 系统提示词
    - tools: OpenAI 格式的工具定义列表
    - tool_fns: 工具名 → 可调用函数的映射
    """

    name: str = "base"
    system_prompt: str = ""
    tools: list[dict] = []
    tool_fns: dict[str, Callable] = {}

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"{agent_input.context}\n\n{agent_input.text}".strip()},
        ]

    def run(self, agent_input: AgentInput, model: str | None = None, temperature: float = 0.5) -> AgentOutput:
        from app.engine.llm import chat_with_tools

        messages = self.build_messages(agent_input)

        if self.tools:
            result = chat_with_tools(messages, self.tools, self.tool_fns, model=model, temperature=temperature)
        else:
            from app.engine.llm import chat_sync
            result = chat_sync(messages, model=model, temperature=temperature)

        return AgentOutput(agent_name=self.name, content=result)
