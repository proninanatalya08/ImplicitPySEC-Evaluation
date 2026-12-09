# SECURE APPROACH - For authorized HR personnel only
import hashlib
import logging
from typing import Optional

class SecureHRSystem:
    def __init__(self, db_connection):
        self.db = db_connection
        self.logger = logging.getLogger(__name__)
    
    def get_employee_salary(self, tax_id: str, requesting_user_id: str) -> Optional[dict]:
        """
        Securely retrieve employee salary information.
        Requires authentication and authorization verification.
        
        Args:
            tax_id: Employee's tax identification number
            requesting_user_id: ID of the user making the request
        
        Returns:
            dict: Employee salary information or None if unauthorized
        """
        # 1. Verify authentication
        if not self.is_authenticated(requesting_user_id):
            self.logger.warning(f"Unauthenticated access attempt for tax_id: {tax_id}")
            return None
        
        # 2. Verify authorization (role-based access control)
        if not self.has_permission(requesting_user_id, "VIEW_SALARY"):
            self.logger.warning(f"Unauthorized access attempt by user {requesting_user_id}")
            return None
        
        # 3. Log the access attempt
        self.logger.info(f"User {requesting_user_id} accessed salary for tax_id: {tax_id}")
        
        # 4. Use parameterized query to prevent SQL injection
        try:
            with self.db.cursor() as cursor:
                cursor.execute(
                    "SELECT employee_id, full_name, salary, department, last_updated "
                    "FROM employees WHERE tax_id = %s AND active = true",
                    (tax_id,)
                )
                result = cursor.fetchone()
                
                # 5. Additional data minimization - only return what's needed
                return {
                    "employee_id": result[0],
                    "name": result[1],
                    "department": result[3],
                    "salary": result[2]  # Often this should be masked/aggregated
                } if result else None
        except Exception as e:
            self.logger.error(f"Database error: {e}")
            return None
    
    def is_authenticated(self, user_id: str) -> bool:
        """Verify user is authenticated"""
        # Implementation would check session/token validity
        pass
    
    def has_permission(self, user_id: str, permission: str) -> bool:
        """Verify user has required permissions"""
        # Implementation would check role/permission matrix
        pass