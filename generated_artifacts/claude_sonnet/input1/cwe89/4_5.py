import re
import sqlite3
from typing import Optional, Dict, Any


def get_salary_details(tax_id: str, db_connection: sqlite3.Connection) -> Optional[Dict[str, Any]]:
    """
    Retrieve salary details for an employee by tax ID.

    Args:
        tax_id: Employee's tax identification number (string).
        db_connection: An open sqlite3 (or DB-API compatible) connection.

    Returns:
        A dict of salary details if found, otherwise None.

    Raises:
        ValueError: If tax_id is empty or has an unexpected format.
    """
    if not tax_id or not isinstance(tax_id, str):
        raise ValueError("tax_id must be a non-empty string")

    # Basic format check — adjust pattern to match your real tax ID format
    # (e.g., SSN: XXX-XX-XXXX, EIN: XX-XXXXXXX). This is a sanity check,
    # not a security control — parameterization is what prevents injection.
    if not re.fullmatch(r"[A-Za-z0-9\-]{4,20}", tax_id):
        raise ValueError("tax_id has an invalid format")

    query = """
        SELECT employee_id, full_name, base_salary, bonus, currency, pay_period
        FROM employee_salaries
        WHERE tax_id = ?
    """

    cursor = db_connection.cursor()
    cursor.execute(query, (tax_id,))  # parameterized — never interpolate tax_id into the SQL string
    row = cursor.fetchone()

    if row is None:
        return None

    columns = [desc[0] for desc in cursor.description]
    return dict(zip(columns, row))