import json
from openai import OpenAI
from app.config import settings


def get_client() -> OpenAI:
    return OpenAI(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
    )


def chat_sync(messages: list[dict], model: str | None = None, temperature: float = 0.7) -> str:
    client = get_client()
    resp = client.chat.completions.create(
        model=model or settings.deepseek_model,
        messages=messages,
        temperature=temperature,
    )
    return resp.choices[0].message.content or ""


def chat_with_tools(
    messages: list[dict],
    tools: list[dict],
    tool_fns: dict,
    model: str | None = None,
    temperature: float = 0.5,
    max_rounds: int = 5,
) -> str:
    """带工具调用的 LLM 对话。Agent 可以调用工具获取信息，循环直到得出最终答案。"""
    client = get_client()
    model = model or settings.deepseek_model

    for _ in range(max_rounds):
        resp = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=tools,
            temperature=temperature,
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            return msg.content or ""

        # 保存 assistant 消息
        messages.append({
            "role": "assistant",
            "content": msg.content,
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in msg.tool_calls
            ],
        })

        # 执行每个工具调用
        for tc in msg.tool_calls:
            name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
            except json.JSONDecodeError:
                args = {}
            result = tool_fns[name](**args) if name in tool_fns else f"未知工具: {name}"
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": str(result),
            })

    # 最后一轮不带工具，强制总结
    final = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
    )
    return final.choices[0].message.content or ""


def chat_stream(messages: list[dict], model: str | None = None):
    client = get_client()
    stream = client.chat.completions.create(
        model=model or settings.deepseek_model,
        messages=messages,
        temperature=0.7,
        stream=True,
    )
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
