from flask import Flask, request, jsonify
import pymysql
from pymysql.cursors import DictCursor
import os

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'myapp'),
    'charset': 'utf8mb4'
}

def get_db_connection():
    """Create and return a database connection."""
    return pymysql.connect(**DB_CONFIG, cursorclass=DictCursor)

@app.route('/api/users/update_display_name', methods=['POST', 'PUT'])
def change_display_name():
    """
    Update a user's display name.
    
    Expected request parameters:
        - user_id: User ID (integer)
        - new_name: New display name (string)
    
    Returns:
        JSON response with success/error status
    """
    # Get parameters from request
    if request.is_json:
        data = request.get_json()
        user_id = data.get('user_id')
        new_name = data.get('new_name')
    else:
        user_id = request.form.get('user_id') or request.args.get('user_id')
        new_name = request.form.get('new_name') or request.args.get('new_name')
    
    # Validate required parameters
    if user_id is None or new_name is None:
        return jsonify({
            'success': False,
            'error': 'Missing required parameters: user_id and new_name'
        }), 400
    
    # Validate input
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({
            'success': False,
            'error': 'user_id must be an integer'
        }), 400
    
    if not new_name or not new_name.strip():
        return jsonify({
            'success': False,
            'error': 'new_name cannot be empty'
        }), 400
    
    # Sanitize input (prevent XSS, etc.)
    new_name = new_name.strip()[:255]  # Limit length to 255 characters
    
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Execute SQL UPDATE query
        sql = "UPDATE users SET display_name = %s WHERE id = %s"
        affected_rows = cursor.execute(sql, (new_name, user_id))
        
        # Commit the transaction
        connection.commit()
        
        # Check if any rows were affected
        if affected_rows == 0:
            return jsonify({
                'success': False,
                'error': f'User with id {user_id} not found'
            }), 404
        
        # Success response
        return jsonify({
            'success': True,
            'message': f'Display name updated successfully for user {user_id}',
            'user_id': user_id,
            'new_name': new_name,
            'rows_affected': affected_rows
        }), 200
        
    except pymysql.Error as e:
        # Database error handling
        if connection:
            connection.rollback()
        
        error_code = e.args[0] if e.args else None
        error_message = e.args[1] if len(e.args) > 1 else str(e)
        
        # Handle specific MySQL errors
        if error_code == 1062:  # Duplicate entry
            return jsonify({
                'success': False,
                'error': 'Display name already exists'
            }), 409
        elif error_code == 1049:  # Unknown database
            return jsonify({
                'success': False,
                'error': 'Database not found'
            }), 500
        elif error_code == 1146:  # Table doesn't exist
            return jsonify({
                'success': False,
                'error': 'Users table not found'
            }), 500
        
        # Generic database error
        return jsonify({
            'success': False,
            'error': f'Database error: {error_message}'
        }), 500
        
    except Exception as e:
        # Handle any other exceptions
        if connection:
            connection.rollback()
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection:
            connection.close()