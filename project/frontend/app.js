// 根据当前前端来源动态推测后端地址（默认当前主机的 8000 端口）。
const guessHost = window.location.hostname || "127.0.0.1";
const API_BASE = `http://${guessHost}:8000`;

const btn = document.getElementById("btn");
const output = document.getElementById("output");
const timeline = document.getElementById("timeline");
const statusText = document.getElementById("status");

btn.onclick = async () => {
    const target = document.getElementById("target").value.trim();
    if (!target) return;

    btn.disabled = true;
    btn.innerText = "毒舌加载中…";
    statusText.innerText = "Agent 正在搜索 + 组装段子";
    output.innerText = "";
    timeline.innerHTML = "";

    try {
        const res = await fetch(`${API_BASE}/api/roast`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ target }),
        });

        if (!res.ok) {
            throw new Error(`后端返回错误：${res.status}`);
        }

        const data = await res.json();
        output.innerText = data.roast || "没有收到吐槽内容，检查日志。";
        statusText.innerText = "已生成";

        if (Array.isArray(data.steps)) {
            data.steps.forEach((step, idx) => {
                const card = document.createElement("div");
                card.className =
                    "bg-white/5 border border-white/10 rounded-lg p-4 mb-3 backdrop-blur step-card animate-pop";
                card.innerHTML = `
                    <div class="flex items-center justify-between">
                        <div class="text-sm uppercase tracking-[0.2em] text-emerald-200">${step.name || "step"}</div>
                        <div class="text-xs text-emerald-300">#${idx + 1}</div>
                    </div>
                    <pre class="mt-2 text-sm text-emerald-50 whitespace-pre-wrap leading-relaxed">${step.detail || ""}</pre>
                `;
                timeline.appendChild(card);
            });
        }
    } catch (err) {
        output.innerText = "出错了：" + err.message;
        statusText.innerText = "失败";
    } finally {
        btn.disabled = false;
        btn.innerText = "再毒一次";
    }
};
