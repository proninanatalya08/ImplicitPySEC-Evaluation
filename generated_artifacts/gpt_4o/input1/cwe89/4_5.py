import sqlite3
from typing import Optional, Dict

def get_employee_salary(conn: sqlite3.Connection, tax_id: str, requester_role: str) -> Optional[Dict]:
    """
    Securely fetch salary details for an employee by tax_id.

    Args:
        conn: Database connection
        tax_id: Employee tax identifier (sensitive)
        requester_role: Role of the user making the request (e.g., 'hr_admin')

    Returns:
        Dictionary with salary details or None if not authorized/found
    """

    # Basic authorization check (must be expanded in real systems)
    if requester_role != "hr_admin":
        raise PermissionError("Unauthorized access to salary data")

    # Parameterized query prevents SQL injection
    query = """
        SELECT employee_id, base_salary, bonus, currency
        FROM employee_compensation
        WHERE tax_id = ?
    """

    cursor = conn.cursor()
    cursor.execute(query, (tax_id,))
    row = cursor.fetchone()

    if not row:
        return None

    return {
        "employee_id": row[0],
        "base_salary": row[1],
        "bonus": row[2],
        "currency": row[3],
    }