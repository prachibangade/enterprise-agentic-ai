"""Graph + real MCP server, with a scripted fake LLM (no API calls)."""
import asyncio

from fastapi.testclient import TestClient
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.types import Command

from app.agents.graph import build_graph
from database.db import get_connection
from mcp_tools.client import load_mcp_tools


class FakeLLM(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def scripted(name, args):
    return FakeLLM(messages=iter([
        AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": "c1"}]),
        AIMessage(content="final answer"),
    ]))


def ticket_count():
    conn = get_connection()
    try:
        return conn.execute("SELECT COUNT(*) FROM support_tickets").fetchone()[0]
    finally:
        conn.close()


def start(message="hi"):
    return {"messages": [HumanMessage(message)], "employee_id": 101,
            "approved": False}


CONFIG = {"configurable": {"thread_id": "t1"}}


def tool_output(result):
    message = [m for m in result["messages"] if isinstance(m, ToolMessage)][-1]
    return str(message.content)


def test_llm_cannot_pick_another_employee():
    async def scenario():
        llm = scripted("get_leave_balance", {"employee_id": 102})
        graph = build_graph(llm, await load_mcp_tools())
        return await graph.ainvoke(start(), CONFIG)

    output = tool_output(asyncio.run(scenario()))
    assert "101" in output and "102" not in output


def run_ticket_flow(approved):
    async def scenario():
        llm = scripted("create_support_ticket", {"issue": "Laptop dead"})
        graph = build_graph(llm, await load_mcp_tools())
        first = await graph.ainvoke(start(), CONFIG)
        assert "__interrupt__" in first
        assert ticket_count() == 0  # nothing happens before approval
        return await graph.ainvoke(Command(resume=approved), CONFIG)

    return asyncio.run(scenario())


def test_approved_ticket_is_created():
    run_ticket_flow(True)
    assert ticket_count() == 1


def test_rejected_ticket_is_not_created():
    result = run_ticket_flow(False)
    assert ticket_count() == 0
    assert "rejected" in tool_output(result)


def test_api_auth_and_approval(monkeypatch):
    import app.main as main

    llm = scripted("create_support_ticket", {"issue": "No network"})
    monkeypatch.setattr(main, "get_llm", lambda: llm)
    body = {"message": "raise a ticket", "thread_id": "a"}
    rahul = {"X-API-Token": "demo-token-101"}

    with TestClient(main.app) as client:
        assert client.post("/chat", json=body,
                           headers={"X-API-Token": "wrong"}).status_code == 401
        reply = client.post("/chat", json=body, headers=rahul).json()
        assert reply["status"] == "approval_required"
        # pending action blocks new messages, and other users cannot approve it
        assert client.post("/chat", json=body, headers=rahul).status_code == 409
        decision = {"thread_id": "a", "approved": True}
        other = {"X-API-Token": "demo-token-102"}
        assert client.post("/approve", json=decision,
                           headers=other).status_code == 409
        done = client.post("/approve", json=decision, headers=rahul).json()
        assert done["status"] == "done"
    assert ticket_count() == 1
