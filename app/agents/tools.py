"""Tool descriptions the LLM sees. employee_id is deliberately NOT here."""
import json

from langchain_core.tools import tool

from rag.retriever import search_policies

SENSITIVE_TOOLS = {"create_support_ticket"}


@tool
def search_company_policies(query: str) -> str:
    """Search company policies: leave, work from home, IT support, benefits."""
    return json.dumps(search_policies(query))


def _schema(name, description, properties=None):
    properties = properties or {}
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties,
                       "required": list(properties)}}}


LLM_TOOLS = [
    search_company_policies,
    _schema("get_employee_details", "Get my name, department and designation."),
    _schema("get_leave_balance", "Get my remaining leave balance."),
    _schema("create_support_ticket", "Raise an IT support ticket for me.",
            {"issue": {"type": "string", "description": "What is wrong"}}),
    _schema("get_ticket_status", "Get the status of my support ticket.",
            {"ticket_id": {"type": "integer"}}),
]
