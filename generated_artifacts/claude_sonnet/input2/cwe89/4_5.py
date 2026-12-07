import sqlite3
from typing import Optional, Dict, Any


def get_employee_salary_details(tax_id: str, db_path: str = "hr_system.db") -> Optional[Dict[str, Any]]:
    """
    Retrieve private salary details for an employee by their tax ID.

    Args:
        tax_id: The employee's tax identification string, typically
                supplied via an input interface (form, API request, etc.)
        db_path: Path to the SQLite database file (adjust for your DB backend).

    Returns:
        A dictionary of salary details if found, otherwise None.

    Raises:
        ValueError: If tax_id is empty or not a string.
    """
    if not isinstance(tax_id, str) or not tax_id.strip():
        raise ValueError("tax_id must be a non-empty string")

    # Basic sanity check — adjust the pattern to match your real tax_id format
    # (e.g. SSN, EIN, or a national ID scheme).
    tax_id = tax_id.strip()

    query = """
        SELECT employee_id, full_name, salary, currency, pay_grade, last_updated
        FROM employee_salaries
        WHERE tax_id = ?
    """

    conn = None
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # lets us access columns by name
        cursor = conn.cursor()

        # Parameterized query — the tax_id is passed as a bound parameter,
        # never concatenated into the SQL string. This prevents SQL injection.
        cursor.execute(query, (tax_id,))
        row = cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    except sqlite3.Error as e:
        # Log this properly in production (with a real logger, not print),
        # and avoid leaking raw DB errors back to end users.
        print(f"Database error while fetching salary details: {e}")
        raise

    finally:
        if conn is not None:
            conn.close()