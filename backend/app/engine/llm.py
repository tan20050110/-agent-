from openai import OpenAI

from app.config import settings


def get_client() -> OpenAI:
    return OpenAI(
        api_key=settings.deepseek_api_key,
        base_url=settings.deepseek_base_url,
    )


def chat_sync(messages: list[dict], model: str | None = None) -> str:
    client = get_client()
    resp = client.chat.completions.create(
        model=model or settings.deepseek_model,
        messages=messages,
        temperature=0.7,
    )
    return resp.choices[0].message.content or ""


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
