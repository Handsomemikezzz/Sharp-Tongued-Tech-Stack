import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.agent import create_agent

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = create_agent()


class RoastRequest(BaseModel):
    target: str
    speak: bool = False


@app.post("/api/roast")
async def roast(req: RoastRequest):
    async def event_generator():
        # run_stream 是同步生成器，但在 FastAPI 中可以通过 yield 逐步输出
        # 如果 agent 内部有大量 IO 阻塞，理想情况下应该用 async 生成器
        # 但这里为了兼容现有代码，我们直接遍历同步生成器
        for event in agent.run_stream(req.target, speak=req.speak):
            # 格式化为 NDJSON (Newline Delimited JSON)
            yield json.dumps(event, ensure_ascii=False) + "\n"

    return StreamingResponse(event_generator(), media_type="application/x-ndjson")
