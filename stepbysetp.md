

# 🚀 Cursor AGENT — Step-by-Step 构建脚本

> 所有步骤必须严格按照顺序执行。
> 所有文件路径必须与 README.md 中一致。

---

# 🥇 **Step 1：创建项目基础结构**

请创建如下目录结构：

```
project/
│
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── config.py
│   ├── tools/
│   │   ├── search_tool.py
│   │   └── hf_api.py
│
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
│
├── requirements.txt
├── .env.example
└── README.md
```

创建完后停止，进入 Step 2。

---

# 🥈 **Step 2：生成 requirements.txt**

内容如下：

```
fastapi
uvicorn
langchain
langchain-community
duckduckgo-search
requests
python-dotenv
jinja2
python-multipart
```

创建完后停止，进入 Step 3。

---

# 🥉 **Step 3：生成 backend/config.py**

创建一个加载环境变量的配置文件：

```python
import os
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "")
```

完成后停止，进入 Step 4。

---

# 🏅 **Step 4：生成 tools/search_tool.py**

实现 DuckDuckGo 搜索（LangChain Tool）：

```python
from langchain.tools import DuckDuckGoSearchRun

def get_search_tool():
    return DuckDuckGoSearchRun()
```

完成后停止，进入 Step 5。

---

# 🏅 **Step 5：生成 tools/hf_api.py**

实现 HuggingFace Inference API 调用（无需本地模型）：

```python
import requests
from config import HF_TOKEN

HF_MODEL_URL = "https://api-inference.huggingface.co/models/Qwen/Qwen2.5-1.5B-Instruct"

def call_hf_api(prompt: str) -> str:
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 300,
            "temperature": 0.8
        }
    }
    response = requests.post(HF_MODEL_URL, headers=headers, json=payload)
    response.raise_for_status()
    data = response.json()

    if isinstance(data, list):
        return data[0]["generated_text"]
    elif "generated_text" in data:
        return data["generated_text"]
    else:
        return str(data)
```

完成后停止，进入 Step 6。

---

# 🏅 **Step 6：生成 backend/agent.py**

构建 LangChain Agent（包含 Search + HF API Tool）

```python
from langchain.agents import initialize_agent, AgentType, Tool
from tools.search_tool import get_search_tool
from tools.hf_api import call_hf_api

def llm_call_tool(query: str) -> str:
    return call_hf_api(query)

def create_agent():
    search = get_search_tool()

    tools = [
        Tool(
            name="web_search",
            func=search.run,
            description="Use this tool to search internet for latest information."
        ),
        Tool(
            name="hf_llm",
            func=llm_call_tool,
            description="Call HuggingFace API to generate text."
        )
    ]

    system_prompt = """
你是一名毒舌技术点评博主，擅长犀利又搞笑的吐槽。
在生成点评之前必须调用 web_search。
输出要求：
- 2~4 句
- 引用搜索内容中的点
- 不要攻击用户，只能吐槽技术本身
- 风格夸张、有比喻、有梗
"""

    agent = initialize_agent(
        tools,
        llm=None,  # 我们不使用 LangChain LLM，直接用 API
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        agent_kwargs={"system_message": system_prompt},
    )

    return agent
```

完成后停止，进入 Step 7。

---

# 🏆 **Step 7：生成 backend/main.py**

实现 FastAPI API：

```python
from fastapi import FastAPI
from pydantic import BaseModel
from agent import create_agent

app = FastAPI()
agent = create_agent()

class RoastRequest(BaseModel):
    target: str

@app.post("/api/roast")
def roast(req: RoastRequest):
    query = f"请对 {req.target} 做出毒舌技术点评。必须带有网络搜索引用点。"
    result = agent.run(query)
    return {"roast": result}
```

完成后进入 Step 8。

---

# 🥇 **Step 8：生成 frontend/index.html**

```html
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8">
    <title>毒舌技术点评 AGENT</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-900 text-white flex items-center justify-center min-h-screen">
    <div class="bg-gray-800 p-8 rounded-xl shadow-xl w-full max-w-lg">
        <h1 class="text-2xl font-bold mb-4 text-center">
            毒舌技术点评 AGENT
        </h1>

        <input id="target"
               class="w-full px-3 py-2 rounded bg-gray-700 mb-4"
               placeholder="输入技术名，例如：Python / Rust / VSCode">

        <button id="btn"
                class="w-full bg-blue-600 hover:bg-blue-500 py-2 rounded">
            生成点评
        </button>

        <div id="output" class="mt-6 whitespace-pre-line text-lg"></div>
    </div>
    <script src="app.js"></script>
</body>
</html>
```

完成后进入 Step 9。

---

# 🥇 **Step 9：生成 frontend/app.js**

```javascript
document.getElementById("btn").onclick = async () => {
    const target = document.getElementById("target").value;
    const btn = document.getElementById("btn");
    const output = document.getElementById("output");

    if (!target) return;

    btn.disabled = true;
    btn.innerText = "生成中…";

    const res = await fetch("/api/roast", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target })
    });

    const data = await res.json();
    output.innerText = data.roast;

    btn.disabled = false;
    btn.innerText = "生成点评";
};
```

完成后进入 Step 10。

---

# 🏅 **Step 10：生成 .env.example**

```
HF_TOKEN=your_huggingface_api_key
```

完成后进入 Step 11。

---

# 🎉 **Step 11：启动后端服务器（开发用）**

Cursor 请自动生成运行说明：

```
uvicorn backend.main:app --reload
```

---

# 🎯 完成！


