import os
import base64
from app.engine.agents.base import BaseAgent, AgentInput


def _describe_image(file_path: str) -> str:
    """读取图片基本信息"""
    if not os.path.exists(file_path):
        return f"图片不存在: {file_path}"
    try:
        from PIL import Image
        img = Image.open(file_path)
        return (
            f"图片信息: 格式={img.format}, 尺寸={img.size[0]}x{img.size[1]}, "
            f"模式={img.mode}, 文件大小={os.path.getsize(file_path)} bytes"
        )
    except Exception as e:
        return f"读取图片失败: {e}"


def _ocr_image(file_path: str) -> str:
    """尝试 OCR 识别图片中的文字"""
    if not os.path.exists(file_path):
        return f"图片不存在: {file_path}"
    try:
        from PIL import Image
        import io
        img = Image.open(file_path)
        # 提取嵌入的文字信息（如果存在）
        exif = img.getexif()
        info_parts = []
        if exif:
            for k, v in exif.items():
                if isinstance(v, str) and len(v) > 1:
                    info_parts.append(str(v)[:500])
        if info_parts:
            return "图片嵌入信息:\n" + "\n".join(info_parts)
        return "该图片无可提取的文字信息（可能需要 OCR 服务或视觉模型）"
    except Exception as e:
        return f"OCR 失败: {e}"


class VisionAgent(BaseAgent):
    name = "vision_agent"
    system_prompt = """你是一位图像分析助手。你可以获取图片的基本属性信息。

注意：当前使用的 DeepSeek 模型不支持多模态视觉识别。对于图片，你只能分析：
1. 图片的格式、尺寸等元数据
2. 图片中嵌入的 EXIF 文字信息

如果用户需要真正的图片内容识别，需要使用支持视觉的模型（如 GPT-4V、Claude Vision 等）。

请诚实地告知你的能力边界，不要编造分析结果。"""

    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_image_info",
                "description": "获取图片的基本信息（格式、尺寸、元数据）",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "图片文件路径"}
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "try_ocr",
                "description": "尝试从图片中提取嵌入的文字信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "图片文件路径"}
                    },
                    "required": ["file_path"],
                },
            },
        },
    ]

    tool_fns = {
        "get_image_info": _describe_image,
        "try_ocr": _ocr_image,
    }

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        image_files = [f for f in agent_input.files if f.get("mime_type", "").startswith("image/")]
        file_list = "\n".join(
            f"- {f['filename']} 路径: {f.get('file_path', '')}" for f in image_files
        )
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"用户任务: {agent_input.text}\n\n图片文件:\n{file_list}\n\n请调用工具获取图片信息。如果不支持分析，请诚实告知。",
            },
        ]
