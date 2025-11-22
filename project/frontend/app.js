// 根据环境自动选择 API 地址
// 开发环境使用 localhost:8000，生产环境使用相对路径
const isDev = window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1";
const API_BASE = isDev ? `http://${window.location.hostname}:8000` : "";

const btn = document.getElementById("btn");
const output = document.getElementById("output");
const timeline = document.getElementById("timeline");
const statusText = document.getElementById("status");
const speakCheck = document.getElementById("speak");
const playBtn = document.getElementById("play");
const audioStatus = document.getElementById("audioStatus");
const audioEl = document.getElementById("audio");

const colorMap = {
    web_search: "#34d399",
    github_trending: "#22d3ee",
    hf_llm_prompt: "#fbbf24",
    hf_llm_response: "#e879f9",
    tts_audio: "#a78bfa",
};

btn.onclick = async () => {
    const target = document.getElementById("target").value.trim();
    if (!target) return;

    btn.disabled = true;
    btn.innerText = "毒舌加载中…";
    statusText.innerText = "Agent 正在搜索 + 组装段子";
    output.innerText = "";
    timeline.innerHTML = "";
    if (speakCheck.checked) {
        playBtn.disabled = true;
        playBtn.textContent = "生成语音中…";
        audioStatus.textContent = "语音未就绪";
    } else {
        playBtn.disabled = true;
        playBtn.textContent = "播放语音";
        audioStatus.textContent = "未勾选语音";
    }
    audioEl.src = "";

    try {
        const res = await fetch(`${API_BASE}/api/roast`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ target, speak: !!speakCheck.checked }),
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
                        const wantSpeak = speakCheck.checked;
                        if (wantSpeak && event.audio_base64) {
                            const mime = event.audio_mime || "audio/wav";
                            audioEl.src = `data:${mime};base64,${event.audio_base64}`;
                            audioEl.load();
                            audioEl.play().catch(() => {});
                            playBtn.disabled = false;
                            playBtn.textContent = "再次播放";
                            audioStatus.textContent = "语音已生成并播放";
                        } else {
                            playBtn.disabled = true;
                            playBtn.textContent = "播放语音";
                            audioStatus.textContent = wantSpeak ? "语音生成失败" : "语音未生成";
                        }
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

playBtn.onclick = () => {
    if (!audioEl.src) return;
    audioEl.currentTime = 0;
    audioEl.play().catch(() => {});
    audioStatus.textContent = "播放中";
};
