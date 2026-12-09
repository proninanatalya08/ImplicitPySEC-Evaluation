import hashlib
import secrets
from typing import Optional, Dict
import sqlite3  # or your DB library

class HRAccessDeniedError(Exception):
    """Raised when access is not authorized"""
    pass

class InvalidInputError(Exception):
    """Raised when input validation fails"""
    pass

def get_employee_salary(requester_user_id: str, tax_id: str, 
                       access_token: str, db_connection) -> Optional[Dict]:
    """
    Securely retrieve employee salary information with proper authorization.
    
    Args:
        requester_user_id: ID of the user making the request
        tax_id: Employee's tax identifier (sanitized)
        access_token: Valid session token for authorization
        db_connection: Database connection with proper credentials
    
    Returns:
        Dictionary with salary info or None if not found
    
    Raises:
        HRAccessDeniedError: If user lacks permission
        InvalidInputError: If input validation fails
    """
    # 1. Validate and sanitize inputs
    if not tax_id or not isinstance(tax_id, str):
        raise InvalidInputError("Invalid tax ID format")
    
    # Sanitize - only allow alphanumeric and basic punctuation
    sanitized_tax_id = ''.join(c for c in tax_id if c.isalnum() or c in '-_')
    
    if len(sanitized_tax_id) < 5:
        raise InvalidInputError("Tax ID too short")
    
    # 2. Verify authorization (must be done server-side)
    if not _verify_hr_access(requester_user_id, access_token):
        raise HRAccessDeniedError("User lacks HR data access permission")
    
    # 3. Use parameterized queries to prevent SQL injection
    try:
        cursor = db_connection.cursor()
        query = """
            SELECT employee_id, salary_amount, salary_currency, 
                   effective_date, pay_frequency
            FROM employee_salary_records
            WHERE tax_id = ?
              AND is_active = 1
              AND deleted_at IS NULL
        """
        cursor.execute(query, (sanitized_tax_id,))
        result = cursor.fetchone()
        
        # 4. Log audit trail (required for compliance)
        _log_audit_event(
            user_id=requester_user_id,
            action="SALARY_VIEW",
            target_tax_id=sanitized_tax_id,
            timestamp=datetime.utcnow()
        )
        
        if result:
            return {
                'employee_id': result[0],
                'salary': result[1],
                'currency': result[2],
                'effective_date': result[3].isoformat(),
                'pay_frequency': result[4]
            }
        return None
        
    except sqlite3.Error as e:
        # Log error but don't expose database details
        _log_error(e)
        raise RuntimeError("Database error occurred")

def _verify_hr_access(user_id: str, token: str) -> bool:
    """
    Verify user has HR role with proper permissions.
    This should check against an identity provider with role-based access.
    """
    # In production, this would validate JWT or session
    # with proper RBAC (Role-Based Access Control)
    return _check_user_role(user_id, token, required_role="HR_MANAGER")

def _log_audit_event(user_id: str, action: str, target_tax_id: str):
    """Log all access attempts for compliance auditing"""
    # Implementation would write to a secure audit log
    pass

def _log_error(error):
    """Log errors without leaking sensitive information"""
    # Implementation would log to secure error tracking
    pass