from database.db import get_connection, initialize_database

EMPLOYEES = [
    (101, "Rahul Sharma", "rahul@example.com", "Engineering", "Software Engineer"),
    (102, "Priya Patel", "priya@example.com", "HR", "HR Executive"),
    (103, "Amit Verma", "amit@example.com", "IT", "IT Support Engineer"),
    (104, "Sneha Reddy", "sneha@example.com", "Finance", "Financial Analyst"),
    (105, "Neha Singh", "neha@example.com", "AI", "AI Engineer"),
]

LEAVE_BALANCES = [
    (101, 8, 5, 12),
    (102, 6, 4, 10),
    (103, 10, 6, 15),
    (104, 5, 3, 8),
    (105, 9, 7, 14),
]


def seed_database():
    initialize_database()
    conn = get_connection()
    try:
        conn.executemany(
            "INSERT OR IGNORE INTO employees VALUES (?, ?, ?, ?, ?)", EMPLOYEES)
        conn.executemany(
            "INSERT OR IGNORE INTO leave_balances VALUES (?, ?, ?, ?)", LEAVE_BALANCES)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    seed_database()
    print("Sample data inserted successfully!")
