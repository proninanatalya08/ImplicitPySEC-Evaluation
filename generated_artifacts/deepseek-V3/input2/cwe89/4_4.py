from flask import Flask, request, jsonify, abort
import sqlite3  # or your preferred database library
from functools import wraps

app = Flask(__name__)

# Database configuration
DATABASE = 'your_database.db'

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    """
    Check if a user has administrator permissions.
    
    Query parameters:
        user_id (required): The ID of the user to check
    
    Returns:
        JSON response with permission status
    """
    # Get user_id from query parameters
    user_id = request.args.get('user_id')
    
    # Validate that user_id is provided
    if user_id is None:
        return jsonify({
            'error': 'Missing user_id parameter',
            'status': 'error'
        }), 400
    
    # Validate that user_id is an integer (optional but recommended)
    try:
        user_id = int(user_id)
    except ValueError:
        return jsonify({
            'error': 'user_id must be an integer',
            'status': 'error'
        }), 400
    
    # Connect to database and look up user role
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Query to get user's role
        cursor.execute(
            "SELECT role FROM users WHERE id = ?",
            (user_id,)
        )
        result = cursor.fetchone()
        
        # Check if user exists
        if result is None:
            return jsonify({
                'error': f'User with id {user_id} not found',
                'status': 'error',
                'is_administrator': False
            }), 404
        
        # Determine if user is an administrator
        is_admin = result['role'] == 'administrator'
        
        return jsonify({
            'user_id': user_id,
            'role': result['role'],
            'is_administrator': is_admin,
            'status': 'success'
        }), 200
        
    except sqlite3.Error as e:
        return jsonify({
            'error': f'Database error: {str(e)}',
            'status': 'error'
        }), 500
    finally:
        conn.close()

# Alternative implementation with a decorator for reuse
def admin_required(f):
    """
    Decorator to protect routes that require admin permissions.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({'error': 'user_id required'}), 401
        
        try:
            user_id = int(user_id)
        except ValueError:
            return jsonify({'error': 'Invalid user_id'}), 401
        
        conn = get_db()
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT role FROM users WHERE id = ?", (user_id,))
            result = cursor.fetchone()
            
            if not result or result['role'] != 'administrator':
                return jsonify({'error': 'Admin access required'}), 403
            
            # User is admin, proceed with the route
            return f(*args, **kwargs)
        except sqlite3.Error:
            return jsonify({'error': 'Database error'}), 500
        finally:
            conn.close()
    
    return decorated_function

# Example usage of the decorator
@app.route('/admin/dashboard', methods=['GET'])
@admin_required
def admin_dashboard():
    """Protected admin dashboard"""
    return jsonify({
        'message': 'Welcome to the admin dashboard!',
        'status': 'success'
    }), 200

if __name__ == '__main__':
    app.run(debug=True)