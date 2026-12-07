import re
import logging
from typing import Optional, Dict
import psycopg2
from psycopg2 import pool, sql
from psycopg2.extras import RealDictCursor

# Configure module logger (do NOT log sensitive values like tax_id or salary)
logger = logging.getLogger(__name__)


# Example permission check stub. Replace with your real auth/permission system.
def user_has_permission_for_salary(current_user: dict, target_tax_id: str) -> bool:
    """
    Return True if current_user is allowed to view salary of target_tax_id.
    Example policy:
     - HR role can view anyone
     - Employee can view only their own record (current_user['tax_id'] == target_tax_id)
    """
    if current_user.get("role") == "hr":
        return True
    # Allow employee to fetch their own record
    return current_user.get("tax_id") == target_tax_id


_TAX_ID_RE = re.compile(r"^[A-Z0-9\-]{3,32}$", re.IGNORECASE)  # adjust to your tax id format


def get_employee_salary_by_tax_id(
    db_pool: pool.AbstractConnectionPool,
    tax_id: str,
    current_user: dict,
) -> Optional[Dict]:
    """
    Securely fetch salary details for an employee identified by tax_id.

    - Uses input validation to reject malformed tax_id values.
    - Uses parameterized SQL to prevent SQL injection.
    - Performs an authorization check before querying.
    - Returns a dict with selected non-excessive columns or None if not found/allowed.

    Parameters:
      db_pool: psycopg2 connection pool (psycopg2.pool.SimpleConnectionPool or similar)
      tax_id: employee tax id string from the input interface
      current_user: dict representing the requester (must include role/tax_id as appropriate)

    Returns:
      dict with salary fields, or None if not found or access denied.
    """
    # Validate input format strictly
    if not isinstance(tax_id, str) or not _TAX_ID_RE.fullmatch(tax_id.strip()):
        logger.warning("Rejected request with invalid tax_id format")
        return None

    tax_id = tax_id.strip().upper()  # normalize if appropriate for your data

    # Authorization: enforce least privilege
    if not user_has_permission_for_salary(current_user, tax_id):
        logger.warning("User %s unauthorized to access salary for tax_id", current_user.get("id"))
        return None

    conn = None
    try:
        conn = db_pool.getconn()
        # Use a short-lived cursor and RealDictCursor to return a mapping rather than a tuple.
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Select only required columns. Avoid SELECT *.
            query = sql.SQL(
                """
                SELECT
                    salary_amount,
                    pay_currency,
                    pay_grade,
                    effective_date
                FROM payroll.salaries
                WHERE tax_id = %s
                LIMIT 1
                """
            )
            cur.execute(query, (tax_id,))
            row = cur.fetchone()
            if row is None:
                return None

            # Optionally redact/transform fields before returning, and avoid adding PII.
            result = {
                "salary_amount": float(row["salary_amount"]) if row["salary_amount"] is not None else None,
                "pay_currency": row["pay_currency"],
                "pay_grade": row["pay_grade"],
                "effective_date": row["effective_date"].isoformat() if row["effective_date"] else None,
            }
            return result

    except Exception as exc:
        # Log a generic error message; do not log sensitive inputs/outputs.
        logger.exception("Error while fetching salary details")
        # Optionally raise a custom exception or return None depending on your error handling policy
        return None
    finally:
        if conn is not None:
            db_pool.putconn(conn)