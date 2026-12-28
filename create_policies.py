from pathlib import Path

import pymupdf

POLICY_DIR = Path(__file__).parent / "data" / "policies"

POLICIES = {
    "leave_policy.pdf": """ENTERPRISE LEAVE POLICY

1. Casual Leave
Employees receive 12 casual leaves annually.
Unused casual leaves cannot be carried forward.

2. Sick Leave
Employees receive 10 sick leaves annually.
A medical certificate is required for sick leave
exceeding three consecutive days.

3. Earned Leave
Employees receive 18 earned leaves annually.
A maximum of 10 unused earned leaves can be
carried forward to the next year.

4. Leave Approval
Planned leave requests must be submitted at
least five working days in advance.
Manager approval is mandatory.""",
    "work_from_home_policy.pdf": """WORK FROM HOME POLICY

Employees can work from home up to two days
per week with manager approval.

Work from home requests must be submitted
at least one working day in advance.

Employees must remain available during
core working hours from 10 AM to 4 PM.

Company VPN must be used when accessing
internal enterprise systems remotely.""",
    "it_support_policy.pdf": """IT SUPPORT POLICY

Employees experiencing hardware or software
issues must raise an IT support ticket.

Critical issues have a target initial
response time of four hours.

Standard issues have a target initial
response time of 24 hours.

Laptop replacement requires approval
from the IT department and reporting manager.

Employees must not install unauthorized software.""",
    "employee_benefits.pdf": """EMPLOYEE BENEFITS POLICY

Employees receive annual health insurance
coverage of INR 500000.

The company provides an annual learning
and development budget of INR 15000.

Employees can request reimbursement for
approved technical certifications.

Reimbursement requires manager approval
and submission of payment receipts.""",
}


def create_policies():
    POLICY_DIR.mkdir(parents=True, exist_ok=True)
    for filename, content in POLICIES.items():
        document = pymupdf.open()
        document.new_page().insert_text((50, 50), content, fontsize=11)
        document.save(POLICY_DIR / filename)
        document.close()
        print(f"Created: {filename}")


if __name__ == "__main__":
    create_policies()
