from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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


@app.post("/api/roast")
def roast(req: RoastRequest):
    result = agent.run(req.target)
    return result
