from app.engine.agents.base import BaseAgent, AgentInput


class GeneralAgent(BaseAgent):
    name = "general_synthesizer"
    system_prompt = (
        "你是一位综合分析师。你的任务是将多个专业分析师的结论整合成一份"
        "完整、连贯的报告。保持逻辑清晰，指出各项分析之间的关联，"
        "给出最终的建议或总结。不要遗漏任何重要发现。"
    )

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"{agent_input.context}\n\n{agent_input.text}".strip()},
        ]
