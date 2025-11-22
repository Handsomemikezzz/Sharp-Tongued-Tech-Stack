from backend.tools.search_tool import get_search_tool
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

    def run(self, target: str) -> dict:
        """
        返回毒舌结果 + Agent 中间步骤，方便前端展示。
        """
        steps = []

        # 1) 搜索
        search_query = f"请获取关于 {target} 的最新信息，用于吐槽点评"
        try:
            evidence = self.search.run(search_query)
        except Exception as exc:  # noqa: BLE001
            evidence = f"ERROR: DuckDuckGo 搜索失败：{exc}"
        steps.append({"name": "web_search", "detail": evidence})

        # 2) 组装 prompt
        user_content = (
            f"检索参考：\n{evidence}\n\n"
            f"请对 {target} 做出 2-4 句毒舌技术点评，需引用检索要点，夸张、有梗。"
        )
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content},
        ]
        steps.append({"name": "hf_llm_prompt", "detail": user_content})

        # 3) 调用 HF
        roast = call_hf_api(messages)
        steps.append({"name": "hf_llm_response", "detail": roast})

        return {"roast": roast, "steps": steps}


def create_agent():
    return SimpleAgent()
