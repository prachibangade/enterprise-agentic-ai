from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]  # new messages are appended
    employee_id: int                         # set by the server, never by the LLM
    approved: bool                           # human decision for sensitive actions
