import requests


def fetch_github_top_repos(topic: str, limit: int = 3) -> str:
    """Fetch top starred GitHub repos related to the topic."""
    topic = (topic or "").strip()
    if not topic:
        return "WARN: 未提供主题，无法搜索 GitHub。"

    query = topic.replace(" ", "+")
    url = (
        "https://api.github.com/search/repositories"
        f"?q={query}&sort=stars&order=desc&per_page={limit}"
    )
    headers = {"Accept": "application/vnd.github+json"}

    try:
        resp = requests.get(url, headers=headers, timeout=10)
        data = resp.json()
    except Exception as exc:  # noqa: BLE001
        return f"ERROR: GitHub 请求失败：{exc}"

    if resp.status_code != 200:
        # 包含 GitHub 返回的 message 便于排查
        return data.get("message") or f"ERROR: GitHub 状态 {resp.status_code}"

    items = data.get("items", [])
    if not items:
        return "WARN: GitHub 未找到相关仓库。"

    lines = []
    for repo in items[:limit]:
        name = repo.get("full_name", "?")
        stars = repo.get("stargazers_count", 0)
        desc = repo.get("description") or ""
        lines.append(f"{name} ⭐{stars} - {desc}")

    return "\n".join(lines)
