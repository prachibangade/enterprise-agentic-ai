"""MCP server that exposes the business functions as tools (stdio transport)."""
from mcp.server.fastmcp import FastMCP

from database import operations

mcp = FastMCP("enterprise-tools", log_level="WARNING")


@mcp.tool()
def get_employee_details(employee_id: int) -> dict:
    """Get the employee's name, email, department and designation."""
    return operations.get_employee_details(employee_id)


@mcp.tool()
def get_leave_balance(employee_id: int) -> dict:
    """Get the employee's remaining casual, sick and earned leave."""
    return operations.get_leave_balance(employee_id)


@mcp.tool()
def create_support_ticket(employee_id: int, issue: str) -> dict:
    """Raise a new IT support ticket. The issue must describe the problem."""
    return operations.create_support_ticket(employee_id, issue)


@mcp.tool()
def get_ticket_status(employee_id: int, ticket_id: int) -> dict:
    """Get the status of one of the employee's support tickets."""
    return operations.get_ticket_status(ticket_id, employee_id)


if __name__ == "__main__":
    mcp.run()
