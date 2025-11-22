// 根据当前前端来源动态推测后端地址（默认当前主机的 8000 端口）。
const guessHost = window.location.hostname || "127.0.0.1";
const API_BASE = `http://${guessHost}:8000`;

const btn = document.getElementById("btn");
const output = document.getElementById("output");
const timeline = document.getElementById("timeline");
const statusText = document.getElementById("status");

const colorMap = {
    web_search: "#34d399",
    github_trending: "#22d3ee",
    hf_llm_prompt: "#fbbf24",
    hf_llm_response: "#e879f9",
};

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

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
        let stepCount = 0;

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split("\n");
            buffer = lines.pop(); // 保留最后一个可能不完整的行

            for (const line of lines) {
                if (!line.trim()) continue;
                try {
                    const event = JSON.parse(line);
                    
                    if (event.type === "step") {
                        stepCount++;
                        const card = document.createElement("div");
                        card.className = "bg-white/5 border border-white/10 rounded-lg p-4 mb-3 backdrop-blur step-card animate-pop";
                        const color = colorMap[event.name] || "#a5b4fc";
                        card.style.borderColor = `${color}66`;
                        card.style.boxShadow = `0 10px 30px -12px ${color}88`;
                        card.innerHTML = `
                            <div class="flex items-center justify-between">
                                <div class="text-sm uppercase tracking-[0.2em]" style="color:${color}">${event.name || "step"}</div>
                                <div class="text-xs" style="color:${color}">#${stepCount}</div>
                            </div>
                            <pre class="mt-2 text-sm text-emerald-50 whitespace-pre-wrap leading-relaxed">${event.detail || ""}</pre>
                        `;
                        timeline.appendChild(card);
                        // 自动滚动到底部
                        timeline.scrollTop = timeline.scrollHeight;
                    } else if (event.type === "result") {
                        output.innerText = event.content;
                        statusText.innerText = "已生成";
                    } else if (event.type === "error") {
                        statusText.innerText = "发生错误";
                        output.innerText += `\n[Error] ${event.message}`;
                    }
                } catch (e) {
                    console.warn("JSON parse error:", e, line);
                }
            }
        }
        
        // 处理缓冲区剩余内容（如果有）
        if (buffer.trim()) {
             try {
                const event = JSON.parse(buffer);
                 if (event.type === "result") {
                    output.innerText = event.content;
                    statusText.innerText = "已生成";
                 }
             } catch (e) {}
        }

    } catch (err) {
        output.innerText = "出错了：" + err.message;
        statusText.innerText = "失败";
    } finally {
        btn.disabled = false;
        btn.innerText = "再毒一次";
    }
};
