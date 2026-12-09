def get_employee_salary_details(employee_id: str, requesting_user_id: str) -> dict:
    """
    Retrieve employee salary details with proper authorization and security.
    
    Args:
        employee_id: The ID to look up
        requesting_user_id: The ID of the person making the request
    
    Returns:
        Salary details dict or None if unauthorized
    """
    # 1. Validate input format
    if not validate_employee_id_format(employee_id):
        raise ValueError("Invalid employee ID format")
    
    # 2. Check authorization (CRITICAL)
    if not user_has_hr_access(requesting_user_id):
        log_unauthorized_access_attempt(requesting_user_id, employee_id)
        raise PermissionError("Insufficient permissions")
    
    # 3. Use parameterized queries (prevents SQL injection)
    query = "SELECT salary, department FROM employees WHERE employee_id = %s"
    result = db.execute(query, (employee_id,))
    
    # 4. Audit log the access
    audit_log(requesting_user_id, "accessed_salary", employee_id)
    
    return result[0] if result else None