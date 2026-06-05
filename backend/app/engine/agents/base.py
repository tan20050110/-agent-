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
