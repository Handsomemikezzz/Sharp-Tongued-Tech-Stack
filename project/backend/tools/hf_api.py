import requests
from backend.config import HF_TOKEN

HF_ROUTER_BASE = "https://router.huggingface.co/v1"
HF_MODEL_ID = "Qwen/Qwen2.5-Coder-32B-Instruct"


def call_hf_api(messages, max_new_tokens: int = 300, temperature: float = 0.8) -> str:
    """
    调用 HuggingFace Inference/Router Chat Completions。
    messages 支持字符串或 OpenAI 风格 message 列表。
    """
    if not HF_TOKEN:
        return "ERROR: HF_TOKEN 未配置，请在 .env 设置你的 HuggingFace API Key。"

    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]

    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "model": HF_MODEL_ID,
        "messages": messages,
        "max_tokens": max_new_tokens,
        "temperature": temperature,
    }

    try:
        r = requests.post(
            f"{HF_ROUTER_BASE}/chat/completions",
            headers=headers,
            json=payload,
            timeout=60,
        )
        data = r.json()
    except Exception as exc:  # noqa: BLE001
        return f"ERROR: 请求/解析 HuggingFace 失败：{exc}"

    if r.status_code != 200:
        return data.get("message") or data.get("error") or f"ERROR: {data}"

    try:
        choice = data.get("choices", [{}])[0]
        msg = choice.get("message", {})
        content = msg.get("content")
        if content:
            return content
        delta = choice.get("delta", {})
        return delta.get("content") or str(data)
    except Exception:  # noqa: BLE001
        return str(data)
