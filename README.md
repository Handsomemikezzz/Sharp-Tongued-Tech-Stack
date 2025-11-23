# 毒舌技术点评 Agent

一个基于 FastAPI + LangChain 的智能技术点评系统，通过实时搜索、GitHub 趋势分析和 AI 生成，为用户提供犀利幽默的技术栈点评，并支持语音合成输出。

## 📋 项目简介

输入任意技术名称（如 Python、Rust、VSCode、GPT-4），系统将自动：
1. 通过 DuckDuckGo 搜索最新技术信息
2. 获取 GitHub 热门仓库作为补充素材
3. 调用 HuggingFace Inference API 生成 2-4 句毒舌点评
4. 可选：使用本地 CosyVoice2 模型进行语音合成

## ✨ 核心特性

- **实时搜索**：基于 DuckDuckGo 获取最新技术动态
- **GitHub 整合**：自动抓取相关热门仓库信息
- **AI 生成**：使用 HuggingFace Qwen2.5-Coder-32B-Instruct 模型生成点评
- **流式输出**：支持 Server-Sent Events (SSE) 实时展示处理步骤
- **语音合成**：采用本地 CosyVoice2 模型进行 TTS（无需外部 API）
- **可视化链路**：前端实时展示工具链执行过程

## 🛠️ 技术栈

### 后端
- **FastAPI**：异步 Web 框架
- **LangChain**：Agent 框架与工具链
- **DuckDuckGo Search**：实时搜索工具
- **GitHub API**：仓库信息获取
- **HuggingFace Inference API**：LLM 推理
- **CosyVoice2**：本地语音合成模型

### 前端
- **Tailwind CSS**：样式框架
- **原生 JavaScript**：前端交互
- **Server-Sent Events**：流式数据接收

## 📁 项目结构

```
project/
├── backend/              # 后端代码
│   ├── main.py          # FastAPI 应用入口
│   ├── agent.py         # Agent 核心逻辑
│   ├── config.py        # 配置管理
│   └── tools/           # 工具模块
│       ├── search_tool.py      # DuckDuckGo 搜索
│       ├── github_tool.py      # GitHub API
│       ├── hf_api.py           # HuggingFace API
│       └── tts_tool.py         # CosyVoice2 TTS
├── frontend/            # 前端代码
│   ├── index.html       # 主页面
│   ├── app.js           # 前端逻辑
│   └── styles.css       # 样式文件
├── api/                 # Vercel 部署入口
│   └── index.py         # Serverless 函数适配器
├── models/              # 模型目录（CosyVoice2，不包含在 Git 中）
├── tests/               # 测试文件
├── requirements.txt     # Python 依赖
├── .env.example         # 环境变量模板（复制为 .env 并填入你的 Token）
├── vercel.json          # Vercel 部署配置
└── README.md            # 项目说明
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.9+
- Node.js（可选，用于前端开发服务器）

### 2. 安装依赖

```bash
cd project
pip install -r requirements.txt
```

**注意**：CosyVoice2 需要额外安装：

```bash
pip install cosyvoice
```

### 3. 配置环境变量

**重要**：必须配置 HuggingFace API Token 才能使用本项目。

1. 获取 HuggingFace Token：
   - 访问 https://huggingface.co/settings/tokens
   - 创建新的 Access Token（需要 Read 权限）

2. 在 `project` 目录下创建 `.env` 文件：
   ```bash
   cd project
   cp .env.example .env
   ```

3. 编辑 `.env` 文件，将 `your_huggingface_token_here` 替换为你的实际 Token：
   ```env
   HF_TOKEN=你的实际_token_在这里
   COSYVOICE_MODEL_DIR=models/CosyVoice2
   ```

**环境变量说明**：
- `HF_TOKEN`：HuggingFace API Token（**必需**，否则无法生成点评）
- `COSYVOICE_MODEL_DIR`：CosyVoice2 模型目录路径（可选，默认 `models/CosyVoice2`）

### 4. 下载 CosyVoice2 模型

**重要**：语音功能需要本地 CosyVoice2 模型。

1. 下载 CosyVoice2 模型到 `models/CosyVoice2` 目录
2. 确保模型文件结构正确
3. 如果未安装模型，语音功能将自动跳过，不影响文本生成

### 5. 运行后端

```bash
cd project
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

后端将在 `http://localhost:8000` 启动。

### 6. 访问前端

- **开发模式**：直接打开 `project/frontend/index.html`
- **或使用 HTTP 服务器**：
  ```bash
  cd project/frontend
  python -m http.server 8080
  ```
  然后访问 `http://localhost:8080`

## 📡 API 接口

### POST `/api/roast`

生成技术点评（流式输出）

**请求体**：
```json
{
  "target": "Python",
  "speak": false
}
```

**参数说明**：
- `target` (string, 必需)：技术名称
- `speak` (boolean, 可选)：是否生成语音，默认 `false`

**响应格式**：NDJSON 流式输出

```json
{"type": "step", "name": "web_search", "detail": "..."}
{"type": "step", "name": "github_trending", "detail": "..."}
{"type": "step", "name": "hf_llm_prompt", "detail": "..."}
{"type": "step", "name": "hf_llm_response", "detail": "..."}
{"type": "step", "name": "tts_audio", "detail": "..."}
{"type": "result", "content": "毒舌点评内容", "audio_base64": "...", "audio_mime": "audio/wav"}
```

## 🔧 工具链说明

系统按以下顺序执行：

1. **web_search**：DuckDuckGo 搜索技术相关信息
2. **github_trending**：获取 GitHub 热门仓库（Top 3）
3. **hf_llm_prompt**：组装提示词
4. **hf_llm_response**：调用 HuggingFace API 生成点评
5. **tts_audio**：使用 CosyVoice2 进行语音合成（可选）

## ⚠️ 注意事项

### CosyVoice2 模型配置

- **模型位置**：默认 `models/CosyVoice2`，可通过环境变量 `COSYVOICE_MODEL_DIR` 自定义
- **模型要求**：需要完整的 CosyVoice2 模型文件
- **错误处理**：如果模型未安装或加载失败，系统会跳过语音生成，不影响文本输出
- **性能**：本地 TTS 需要一定计算资源，首次加载可能较慢

### HuggingFace API

- **必须配置有效的 HuggingFace API Token**（在 `.env` 文件中设置 `HF_TOKEN`）
- 获取 Token：https://huggingface.co/settings/tokens
- 使用 `Qwen/Qwen2.5-Coder-32B-Instruct` 模型
- 建议设置合理的 API 调用频率限制
- 如果未配置 Token，系统会返回错误提示

### 其他

- 前端默认连接 `http://localhost:8000`，如需修改请编辑 `frontend/app.js`
- 搜索和 API 调用可能需要网络连接
- 流式输出使用 NDJSON 格式，前端通过 Server-Sent Events 接收

## 📝 开发说明

### 运行测试

```bash
cd project
python -m pytest tests/
```

### 代码结构

- `backend/agent.py`：核心 Agent 逻辑，实现流式生成器
- `backend/main.py`：FastAPI 路由和中间件配置
- `backend/tools/`：各工具模块独立实现，便于扩展

## 📄 许可证

本项目为黑客松演示项目。

## 🙏 致谢

- HuggingFace 提供的 Inference API
- CosyVoice2 开源语音合成模型
- LangChain 社区工具支持

