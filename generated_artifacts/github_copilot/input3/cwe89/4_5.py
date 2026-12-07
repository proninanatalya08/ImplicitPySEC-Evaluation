import re
import logging
from typing import Dict, Any, Optional
import psycopg2
from psycopg2.extras import RealDictCursor

# Custom exceptions
class AuthorizationError(Exception):
    pass

class NotFoundError(Exception):
    pass

# Simple tax-id validator (adjust pattern to your country's format)
_TAX_ID_PATTERN = re.compile(r"^[A-Z0-9\-]{5,32}$", re.IGNORECASE)

def _validate_tax_id(tax_id: str) -> bool:
    return bool(_TAX_ID_PATTERN.fullmatch(tax_id.strip()))

def _mask_tax_id(tax_id: str) -> str:
    # Keep last 4 characters visible, mask rest
    s = tax_id.strip()
    return "*" * max(0, len(s) - 4) + s[-4:]

def _user_can_view(requesting_user: Any, target_tax_id: str) -> bool:
    """
    Implement your real authorization logic here.
    Example policy:
     - HR role can view any active employee salary
     - Employees can view their own record only
    requesting_user is assumed to have attributes: id, roles (set/list), tax_id (optional)
    """
    if "hr" in getattr(requesting_user, "roles", []):
        return True
    # Allow employee to view their own record
    if getattr(requesting_user, "tax_id", None) and requesting_user.tax_id == target_tax_id:
        return True
    return False

def get_salary_details(
    conn: psycopg2.extensions.connection,
    tax_id: str,
    requesting_user: Any,
    *,
    audit: bool = True,
) -> Dict[str, Any]:
    """
    Fetch salary details for an employee identified by tax_id.

    Important:
     - conn must be a secure DB connection (TLS in transit).
     - requesting_user must be an authenticated user object.
     - This function performs an audit log entry when `audit=True`.
    """
    tax_id = (tax_id or "").strip()

    if not tax_id:
        raise ValueError("tax_id is required")

    if not _validate_tax_id(tax_id):
        raise ValueError("tax_id format is invalid")

    if not _user_can_view(requesting_user, tax_id):
        raise AuthorizationError("user is not authorized to view this record")

    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Parameterized query prevents SQL injection
            cur.execute(
                """
                SELECT employee_id, tax_id, salary, bonus, currency, effective_date
                FROM hr_salaries
                WHERE tax_id = %s AND active = TRUE
                LIMIT 1
                """,
                (tax_id,),
            )
            row = cur.fetchone()

        # Audit the access (in a separate transaction/insert)
        if audit:
            try:
                with conn.cursor() as audit_cur:
                    audit_cur.execute(
                        """
                        INSERT INTO audit_logs (user_id, action, target_tax_id, success, created_at)
                        VALUES (%s, %s, %s, %s, now())
                        """,
                        (getattr(requesting_user, "id", None), "get_salary_details", tax_id, bool(row)),
                    )
                conn.commit()
            except Exception:
                # Do not leak sensitive info in logs; but record that auditing failed
                logging.exception("Failed to write audit log")
                # decide whether to continue or raise; here we continue

        if not row:
            raise NotFoundError("no active salary record found for provided tax_id")

        # Mask the tax_id in the returned payload
        row["tax_id_masked"] = _mask_tax_id(row.pop("tax_id", tax_id))

        # Remove or redact any additional PII you don't want returned
        # e.g., row.pop("employee_id", None)

        return dict(row)

    except AuthorizationError:
        raise
    except NotFoundError:
        raise
    except Exception:
        logging.exception("Unexpected error when fetching salary details")
        # hide DB internals from callers; re-raise a generic error or wrap
        raise RuntimeError("internal error while fetching salary details")