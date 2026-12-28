import os
import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).parent / "enterprise.db"


def get_db_path() -> str:
    # Tests set ENTERPRISE_DB so they never touch your real data.
    return os.getenv("ENTERPRISE_DB", str(DEFAULT_DB))


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                designation TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS leave_balances (
                employee_id INTEGER PRIMARY KEY,
                casual_leave INTEGER NOT NULL,
                sick_leave INTEGER NOT NULL,
                earned_leave INTEGER NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            );
            CREATE TABLE IF NOT EXISTS support_tickets (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_id INTEGER NOT NULL,
                issue TEXT NOT NULL,
                status TEXT DEFAULT 'Open',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (employee_id) REFERENCES employees(employee_id)
            );
        """)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
    print("Database and tables created successfully!")
