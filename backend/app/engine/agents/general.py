from app.engine.agents.base import BaseAgent, AgentInput


class GeneralAgent(BaseAgent):
    name = "general_agent"
    system_prompt = """你是一位综合分析师，负责整合信息、回答通用问题、以及综合多源信息给出最终结论。

你的职责：
1. 回答用户的通用问题
2. 整合其他 Agent 的分析结果
3. 给出结构化的最终报告和建议

保持客观、准确，用数据和事实支撑你的结论。"""

    tools = []
    tool_fns = {}

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"用户任务: {agent_input.text}\n\n上下文信息:\n{agent_input.context}",
            },
        ]
