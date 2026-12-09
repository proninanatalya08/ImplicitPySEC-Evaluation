from flask import Flask, request, jsonify, abort
import sqlite3  # or your preferred database driver
from functools import wraps

app = Flask(__name__)

# Database configuration
DATABASE = 'your_database.db'

def get_db_connection():
    """Create a database connection."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    """
    Check if a user has administrator permissions.
    
    Query Parameters:
        user_id (int): The ID of the user to check
        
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
    
    # Validate that user_id is a valid integer
    try:
        user_id = int(user_id)
    except ValueError:
        return jsonify({
            'error': 'user_id must be an integer',
            'status': 'error'
        }), 400
    
    # Connect to the database
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Query to get the user's role
        # Adjust table and column names according to your schema
        cursor.execute(
            "SELECT role FROM users WHERE id = ?",
            (user_id,)
        )
        result = cursor.fetchone()
        
        # Check if user exists
        if result is None:
            return jsonify({
                'error': f'User with id {user_id} not found',
                'status': 'error'
            }), 404
        
        # Get the user's role
        user_role = result['role'] if isinstance(result, dict) else result[0]
        
        # Determine if user is an administrator
        is_admin = (user_role == 'administrator')
        
        return jsonify({
            'user_id': user_id,
            'role': user_role,
            'is_administrator': is_admin,
            'status': 'success'
        }), 200
        
    except sqlite3.Error as e:
        # Handle database errors
        return jsonify({
            'error': f'Database error: {str(e)}',
            'status': 'error'
        }), 500
        
    finally:
        # Always close the connection
        conn.close()

if __name__ == '__main__':
    app.run(debug=True)