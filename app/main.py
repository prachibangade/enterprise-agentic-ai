import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from pydantic import BaseModel, Field

from app.agents.graph import build_graph
from app.config import DEMO_TOKENS, get_llm
from database.seed import seed_database
from mcp_tools.client import load_mcp_tools

logger = logging.getLogger("assistant")


@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    app.state.graph = build_graph(get_llm(), await load_mcp_tools())
    yield


app = FastAPI(title="Enterprise Agentic AI Assistant", lifespan=lifespan)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    thread_id: str = Field(min_length=1, max_length=64)


class ApprovalRequest(BaseModel):
    thread_id: str = Field(min_length=1, max_length=64)
    approved: bool


def current_employee(x_api_token: str = Header()) -> int:
    if x_api_token not in DEMO_TOKENS:
        raise HTTPException(401, "Invalid token")
    return DEMO_TOKENS[x_api_token]


def thread_config(employee_id: int, thread_id: str) -> dict:
    # The employee id is part of the key, so users cannot open others' threads.
    return {"configurable": {"thread_id": f"{employee_id}:{thread_id}"},
            "recursion_limit": 12}


async def run(graph, payload, config) -> dict:
    try:
        result = await graph.ainvoke(payload, config)
    except Exception as error:
        logger.exception("Agent run failed")
        if "RateLimit" in type(error).__name__:
            raise HTTPException(429, "Free-tier limit reached. Wait a minute.")
        raise HTTPException(502, f"Agent failed: {type(error).__name__}")
    if "__interrupt__" in result:
        return {"status": "approval_required",
                "actions": result["__interrupt__"][0].value}
    return {"status": "done", "answer": result["messages"][-1].content}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(body: ChatRequest, request: Request,
               employee_id: int = Depends(current_employee)):
    graph = request.app.state.graph
    config = thread_config(employee_id, body.thread_id)
    if (await graph.aget_state(config)).interrupts:
        raise HTTPException(409, "Approve or reject the pending action first")
    payload = {"messages": [HumanMessage(body.message)],
               "employee_id": employee_id, "approved": False}
    return await run(graph, payload, config)


@app.post("/approve")
async def approve(body: ApprovalRequest, request: Request,
                  employee_id: int = Depends(current_employee)):
    graph = request.app.state.graph
    config = thread_config(employee_id, body.thread_id)
    if not (await graph.aget_state(config)).interrupts:
        raise HTTPException(409, "Nothing is waiting for approval")
    return await run(graph, Command(resume=body.approved), config)
