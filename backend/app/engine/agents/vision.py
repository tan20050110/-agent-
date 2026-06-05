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
