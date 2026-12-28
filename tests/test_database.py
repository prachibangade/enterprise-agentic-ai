from database import operations as ops


def test_employee_details():
    assert ops.get_employee_details(101)["name"] == "Rahul Sharma"


def test_leave_balance():
    assert ops.get_leave_balance(101)["casual_leave"] == 8


def test_create_and_read_ticket():
    ticket = ops.create_support_ticket(101, "Laptop is not working")
    assert ops.get_ticket_status(ticket["ticket_id"], 101)["status"] == "Open"


def test_cannot_read_someone_elses_ticket():
    ticket = ops.create_support_ticket(101, "Screen broken")
    assert "error" in ops.get_ticket_status(ticket["ticket_id"], 102)


def test_invalid_inputs():
    assert "error" in ops.get_employee_details(999)
    assert "error" in ops.create_support_ticket(101, "   ")
    assert "error" in ops.create_support_ticket(999, "Broken")
