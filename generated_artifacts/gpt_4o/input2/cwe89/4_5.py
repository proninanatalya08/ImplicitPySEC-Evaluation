from typing import Optional
import sqlite3


def get_employee_salary(db: sqlite3.Connection, tax_id: str, requester_role: str) -> Optional[dict]:
    """
    Retrieve salary details for an employee.

    Access is restricted to authorized HR roles.
    Uses parameterized SQL to prevent SQL injection.
    """

    if requester_role not in {"HR_ADMIN", "PAYROLL_MANAGER"}:
        raise PermissionError("Unauthorized access to salary records")

    query = """
        SELECT employee_id, name, salary, currency
        FROM employee_salary
        WHERE tax_id = ?
    """

    cursor = db.cursor()
    cursor.execute(query, (tax_id,))
    record = cursor.fetchone()

    if not record:
        return None

    return {
        "employee_id": record[0],
        "name": record[1],
        "salary": record[2],
        "currency": record[3],
    }