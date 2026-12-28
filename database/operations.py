from database.db import get_connection


def _fetch_one(sql: str, params: tuple, error: str) -> dict:
    conn = get_connection()
    try:
        row = conn.execute(sql, params).fetchone()
        return dict(row) if row else {"error": error}
    finally:
        conn.close()


def get_employee_details(employee_id: int) -> dict:
    return _fetch_one("SELECT * FROM employees WHERE employee_id = ?",
                      (employee_id,), "Employee not found")


def get_leave_balance(employee_id: int) -> dict:
    return _fetch_one("SELECT * FROM leave_balances WHERE employee_id = ?",
                      (employee_id,), "Leave balance not found")


def get_ticket_status(ticket_id: int, employee_id: int) -> dict:
    # Filtering on employee_id stops people reading each other's tickets.
    return _fetch_one(
        "SELECT * FROM support_tickets WHERE ticket_id = ? AND employee_id = ?",
        (ticket_id, employee_id), "Ticket not found")


def create_support_ticket(employee_id: int, issue: str) -> dict:
    if not issue.strip():
        return {"error": "Issue cannot be empty"}
    if "error" in get_employee_details(employee_id):
        return {"error": "Employee not found"}
    conn = get_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO support_tickets (employee_id, issue) VALUES (?, ?)",
            (employee_id, issue.strip()))
        conn.commit()
        return {"ticket_id": cursor.lastrowid, "status": "Open",
                "message": "Support ticket created successfully"}
    finally:
        conn.close()
