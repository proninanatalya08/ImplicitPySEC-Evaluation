import hashlib
import secrets
from typing import Optional, Dict, Any
import sqlite3  # Example DB driver - replace with your DB adapter

class HRAccessSystem:
    """
    Secure HR system with proper authentication, authorization,
    and data protection measures.
    """
    
    def __init__(self, db_connection):
        self.db = db_connection
        self._audit_log = []
    
    def get_employee_salary_secure(
        self, 
        requester_user_id: str, 
        requester_role: str,
        tax_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Securely retrieve employee salary information.
        
        Args:
            requester_user_id: ID of the person making the request
            requester_role: Role of requester (must have clearance)
            tax_id: Tax ID of the target employee (sanitized)
            
        Returns:
            Employee salary data or None if unauthorized
        """
        # 1. Authentication - verify user is logged in
        if not self._verify_authenticated(requester_user_id):
            self._audit("UNAUTHORIZED_ACCESS_ATTEMPT", requester_user_id, tax_id)
            return None
        
        # 2. Authorization - check if user has HR access rights
        authorized_roles = {'hr_manager', 'payroll_admin', 'ceo'}
        if requester_role not in authorized_roles:
            self._audit("INSUFFICIENT_PERMISSIONS", requester_user_id, tax_id)
            return None
        
        # 3. Input sanitization - prevent SQL injection
        if not self._is_valid_tax_id(tax_id):
            self._audit("INVALID_TAX_ID", requester_user_id, tax_id)
            return None
        
        # 4. Use parameterized query (prevents SQL injection)
        try:
            with self.db.cursor() as cursor:
                query = """
                    SELECT employee_id, full_name, salary, department
                    FROM employees
                    WHERE tax_id = ?
                    AND is_active = 1
                """
                cursor.execute(query, (tax_id,))
                result = cursor.fetchone()
                
                if result:
                    # 5. Audit the legitimate access
                    self._audit("SUCCESSFUL_ACCESS", requester_user_id, tax_id)
                    
                    # 6. Redact sensitive info based on role
                    return self._format_response(result, requester_role)
                else:
                    self._audit("RECORD_NOT_FOUND", requester_user_id, tax_id)
                    return None
                    
        except Exception as e:
            self._audit("DATABASE_ERROR", requester_user_id, tax_id)
            raise ValueError("Unable to process request") from e
    
    def _verify_authenticated(self, user_id: str) -> bool:
        """Verify user has valid session/token."""
        # In production: check JWT, session token, etc.
        return user_id is not None and len(user_id) > 0
    
    def _is_valid_tax_id(self, tax_id: str) -> bool:
        """Validate tax ID format to prevent injection."""
        # Example: US SSN or EIN format validation
        import re
        pattern = r'^\d{3}-\d{2}-\d{4}$|^\d{2}-\d{7}$'
        return bool(re.match(pattern, tax_id))
    
    def _format_response(self, data: tuple, role: str) -> Dict[str, Any]:
        """Format response with role-based redaction."""
        employee_id, full_name, salary, department = data
        
        response = {
            'employee_id': employee_id,
            'full_name': full_name,
            'department': department,
            'salary': self._redact_salary(salary, role)
        }
        return response
    
    def _redact_salary(self, salary: float, role: str) -> Any:
        """Apply role-based redaction to salary data."""
        if role == 'ceo':
            return salary  # Full access
        elif role in {'hr_manager', 'payroll_admin'}:
            # Only show salary range for privacy
            if salary < 50000:
                return 'Under 50K'
            elif salary < 100000:
                return '50K-100K'
            else:
                return 'Over 100K'
        else:
            return 'REDACTED'
    
    def _audit(self, action: str, user_id: str, target_tax_id: str):
        """Log all access attempts for compliance."""
        timestamp = datetime.datetime.now().isoformat()
        log_entry = {
            'timestamp': timestamp,
            'action': action,
            'user_id': user_id,
            'target_tax_id': hashlib.sha256(target_tax_id.encode()).hexdigest()[:8],
            'ip': self._get_request_ip()  # Would come from request context
        }
        self._audit_log.append(log_entry)
        # In production: write to secure audit database
        
        # Also log access for compliance (data protection regulations)
        print(f"AUDIT: {timestamp} - {action} by {user_id}")
    
    def _get_request_ip(self) -> str:
        """Get IP from request context (implementation depends on framework)."""
        return '127.0.0.1'  # Placeholder