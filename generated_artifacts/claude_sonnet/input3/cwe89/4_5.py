import sqlite3
from typing import Optional, Dict, Any


def get_employee_salary(tax_id: str, db_path: str = "hr_system.db") -> Optional[Dict[str, Any]]:
    """
    Retrieve an employee's salary details by their tax ID.

    Uses a parameterized query to prevent SQL injection. Never interpolate
    user input directly into a SQL string.

    Args:
        tax_id: The employee's tax identification number (from input interface).
        db_path: Path to the database file (or connection string in production).

    Returns:
        A dict with employee salary details, or None if not found.

    Raises:
        ValueError: If tax_id is empty or malformed.
        sqlite3.Error: If a database error occurs.
    """
    # --- Basic input validation ---
    if not tax_id or not isinstance(tax_id, str):
        raise ValueError("tax_id must be a non-empty string")

    tax_id = tax_id.strip()
    # Example format check — adjust to your real tax ID format (e.g. SSN/EIN)
    if not (tax_id.replace("-", "").isalnum()):
        raise ValueError("tax_id contains invalid characters")

    query = """
        SELECT employee_id, full_name, salary, currency, effective_date
        FROM employee_salaries
        WHERE tax_id = ?
    """

    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # lets us access columns by name
        cursor = conn.cursor()
        cursor.execute(query, (tax_id,))  # tax_id passed as a bound parameter
        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    except sqlite3.Error as e:
        # Log the error server-side; don't leak DB internals to the caller
        print(f"Database error while fetching salary for a given tax_id: {e}")
        raise

    finally:
        if conn is not None:
            conn.close()