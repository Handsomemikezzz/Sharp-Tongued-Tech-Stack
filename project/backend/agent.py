from backend.tools.search_tool import get_search_tool
from backend.tools.github_tool import fetch_github_top_repos
from backend.tools.tts_tool import text_to_speech
from backend.tools.hf_api import call_hf_api


class SimpleAgent:
    def __init__(self):
        self.search = get_search_tool()
        self.system_prompt = """
你是一名毒舌技术点评博主，擅长犀利又搞笑的吐槽。
在生成点评之前必须调用 web_search。
输出要求：
- 2~4 句
- 引用搜索内容中的点
- 不要攻击用户，只能吐槽技术本身
- 风格夸张、有比喻、有梗
"""

    def run_stream(self, target: str, speak: bool = False):
        """
        生成器模式：逐步 yield 中间步骤和最终结果。
        """
        steps_common = {"type": "step"}

        # 1) DuckDuckGo 搜索
        search_query = f"请获取关于 {target} 的最新信息，用于吐槽点评"
        try:
            evidence = self.search.run(search_query)
        except Exception as exc:  # noqa: BLE001
            evidence = f"ERROR: DuckDuckGo 搜索失败：{exc}"
        yield {**steps_common, "name": "web_search", "detail": evidence}

        # 2) GitHub 热门仓库补充素材
        github_refs = fetch_github_top_repos(target, limit=3)
        yield {**steps_common, "name": "github_trending", "detail": github_refs}

        # 3) 组装 prompt
        user_content = (
            f"检索参考：\n{evidence}\n\n"
            f"GitHub 热点：\n{github_refs}\n\n"
            f"请对 {target} 做出 2-4 句毒舌技术点评，需引用检索要点，夸张、有梗。"
        )
        yield {**steps_common, "name": "hf_llm_prompt", "detail": user_content}

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]

        # 4) 调用 HF
        try:
            roast = call_hf_api(messages)
            yield {**steps_common, "name": "hf_llm_response", "detail": roast}
        except Exception as exc:  # noqa: BLE001
            roast = ""
            yield {"type": "error", "message": str(exc)}

        # 5) 语音合成（若用户勾选）
        tts_payload = None
        tts_msg = ""
        if speak:
            if roast:
                tts_payload, tts_err = text_to_speech(roast)
                if tts_err:
                    tts_msg = tts_err
                else:
                    size = len(tts_payload.get("audio_base64", "")) // 4
                    tts_msg = f"语音生成成功（base64≈{size}B）。"
            else:
                tts_msg = "WARN: 无可用文本，跳过语音合成。"
            yield {**steps_common, "name": "tts_audio", "detail": tts_msg}
        else:
            yield {**steps_common, "name": "tts_audio", "detail": "未勾选语音，跳过生成。"}

        yield {
            "type": "result",
            "content": roast,
            "audio_base64": (tts_payload or {}).get("audio_base64"),
            "audio_mime": (tts_payload or {}).get("mime"),
        }

    def run(self, target: str, speak: bool = False) -> dict:
        """
        同步封装：收集步骤 + 最终结果，返回给前端。
        """
        steps = []
        roast = ""
        audio_base64 = None
        audio_mime = None
        errors = []
        for event in self.run_stream(target, speak=speak):
            if event["type"] == "step":
                steps.append({"name": event.get("name"), "detail": event.get("detail")})
            elif event["type"] == "result":
                roast = event.get("content", "")
                audio_base64 = event.get("audio_base64")
                audio_mime = event.get("audio_mime")
            elif event["type"] == "error":
                errors.append(event.get("message"))

        if errors and not roast:
            roast = " / ".join(errors)

        return {
            "roast": roast,
            "steps": steps,
            "audio_base64": audio_base64,
            "audio_mime": audio_mime,
        }


def create_agent():
    return SimpleAgent()
