# 毒舌技术点评 AGENT

FastAPI + LangChain 黑客松演示：网页输入技术名，自动搜索并用 HuggingFace Inference API 生成毒舌点评。

## 结构
- backend/: FastAPI、LangChain Agent 及工具
- frontend/: 简单静态页
- requirements.txt: 依赖清单

## 运行后端（开发）
```bash
uvicorn backend.main:app --reload
```
