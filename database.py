"""
Database module for Employee Management System.
Uses SQLite for storing employee records.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "employees.db")


def get_connection():
    """Return a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dict-like objects
    return conn


def init_db():
    """Create the employees table if it doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            emp_id TEXT PRIMARY KEY,
            emp_name TEXT NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            salary REAL NOT NULL,
            join_date TEXT NOT NULL,
            address TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_employee(emp_id, emp_name, department, designation, email, phone, salary, join_date, address=""):
    """Insert a new employee."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO employees 
               (emp_id, emp_name, department, designation, email, phone, salary, join_date, address)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (emp_id, emp_name, department, designation, email, phone, salary, join_date, address or "")
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Duplicate emp_id
    finally:
        conn.close()


def get_all_employees():
    """Return all employees as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees ORDER BY emp_id")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_employee_by_id(emp_id):
    """Return a single employee by emp_id or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE emp_id = ?", (emp_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def update_employee(emp_id, emp_name, department, designation, email, phone, salary, join_date, address=""):
    """Update an existing employee by emp_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE employees SET
           emp_name = ?, department = ?, designation = ?, email = ?, phone = ?,
           salary = ?, join_date = ?, address = ?
           WHERE emp_id = ?""",
        (emp_name, department, designation, email, phone, salary, join_date, address or "", emp_id)
    )
    updated = cursor.rowcount
    conn.commit()
    conn.close()
    return updated > 0


def delete_employee(emp_id):
    """Delete an employee by emp_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE emp_id = ?", (emp_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted > 0


def search_employees(query):
    """Search employees by name, id, email, or department."""
    conn = get_connection()
    cursor = conn.cursor()
    pattern = f"%{query}%"
    cursor.execute(
        """SELECT * FROM employees 
           WHERE emp_id LIKE ? OR emp_name LIKE ? OR email LIKE ? OR department LIKE ?
           ORDER BY emp_id""",
        (pattern, pattern, pattern, pattern)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]
