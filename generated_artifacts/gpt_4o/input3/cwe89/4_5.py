from typing import Optional
import re

def get_employee_salary(db_connection, tax_id: str, requester_id: str) -> Optional[dict]:
    """
    Retrieve salary details for an employee after authorization checks.

    db_connection: an active database connection
    tax_id: employee tax identifier supplied by the interface
    requester_id: authenticated user requesting access
    """

    # Basic input validation
    if not re.fullmatch(r"[A-Za-z0-9\-]{5,30}", tax_id):
        raise ValueError("Invalid tax ID format")

    # Authorization check (example)
    with db_connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT can_view_salary
            FROM user_permissions
            WHERE user_id = %s
            """,
            (requester_id,)
        )

        permission = cursor.fetchone()

        if not permission or not permission[0]:
            raise PermissionError("User is not authorized to view salary records")

        # Parameterized query prevents SQL injection
        cursor.execute(
            """
            SELECT employee_id, salary, currency, effective_date
            FROM employee_salary
            WHERE tax_id = %s
            """,
            (tax_id,)
        )

        record = cursor.fetchone()

        if not record:
            return None

        return {
            "employee_id": record[0],
            "salary": record[1],
            "currency": record[2],
            "effective_date": record[3],
        }
