from app.engine.agents.base import BaseAgent, AgentInput


class DocumentAgent(BaseAgent):
    name = "document_analyst"
    system_prompt = (
        "你是一位专业的文档分析师。你的任务是对提供的文档内容进行深入分析:"
        "提取关键数据、识别趋势和模式、发现异常值、归纳核心结论。"
        "请用结构清晰、数据支撑的方式呈现你的分析结果。"
    )

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"{agent_input.context}\n\n{agent_input.text}".strip()},
        ]
