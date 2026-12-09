from flask import Flask, request, jsonify, abort
import psycopg2
import os
from psycopg2.extras import RealDictCursor
from functools import wraps

app = Flask(__name__)

# Database configuration (using environment variables for security)
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'database': os.environ.get('DB_NAME', 'mydb'),
    'user': os.environ.get('DB_USER', 'postgres'),
    'password': os.environ.get('DB_PASSWORD', 'password'),
    'port': os.environ.get('DB_PORT', 5432)
}

def get_db_connection():
    """Create and return a database connection."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        app.logger.error(f"Database connection error: {e}")
        raise

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    """
    Check if a user has administrator privileges.
    
    Query Parameters:
        user_id (str): The ID of the user to check
        
    Returns:
        JSON response with permission status
    """
    # Get user_id from query parameters
    user_id = request.args.get('user_id')
    
    # Validate user_id is provided
    if not user_id:
        return jsonify({
            'error': 'Missing user_id parameter',
            'status': 'error'
        }), 400
    
    # Validate user_id format (optional - adjust as needed)
    if not user_id.isdigit():
        return jsonify({
            'error': 'user_id must be a valid integer',
            'status': 'error'
        }), 400
    
    conn = None
    cursor = None
    
    try:
        # Establish database connection
        conn = get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        # Query to check user role - Using parameterized query to prevent SQL injection
        query = """
            SELECT role, username 
            FROM users 
            WHERE id = %s
        """
        cursor.execute(query, (user_id,))
        user = cursor.fetchone()
        
        # Check if user exists
        if not user:
            return jsonify({
                'is_administrator': False,
                'status': 'user_not_found',
                'message': f'User with ID {user_id} not found'
            }), 404
        
        # Determine if user is an administrator
        is_admin = user['role'] == 'administrator'
        
        return jsonify({
            'is_administrator': is_admin,
            'user_id': user_id,
            'username': user['username'],
            'role': user['role'],
            'status': 'success'
        }), 200
        
    except psycopg2.IntegrityError as e:
        app.logger.error(f"Database integrity error: {e}")
        return jsonify({
            'error': 'Database integrity error',
            'status': 'error'
        }), 500
        
    except psycopg2.Error as e:
        app.logger.error(f"Database query error: {e}")
        return jsonify({
            'error': 'Database error occurred',
            'status': 'error'
        }), 500
        
    except Exception as e:
        app.logger.error(f"Unexpected error: {e}")
        return jsonify({
            'error': 'An unexpected error occurred',
            'status': 'error'
        }), 500
        
    finally:
        # Always close cursor and connection
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Add a decorator version for reusability
def admin_required(f):
    """Decorator to check if the requesting user is an admin."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'user_id required'}), 401
        
        # Reuse the check_permission logic
        with app.test_request_context(f'/admin/check-permission?user_id={user_id}'):
            response = check_permission()
            data = response[0] if isinstance(response, tuple) else response
            
            if isinstance(data, dict) and data.get('is_administrator'):
                return f(*args, **kwargs)
            else:
                return jsonify({'error': 'Admin privileges required'}), 403
    
    return decorated_function

# Example usage of the decorator
@app.route('/admin/sensitive-action', methods=['POST'])
@admin_required
def sensitive_action():
    """Example protected admin route."""
    return jsonify({'message': 'Sensitive action performed successfully'}), 200

if __name__ == '__main__':
    app.run(debug=True)