from flask import Flask, request, jsonify
import pymysql
import pymysql.cursors
import re

app = Flask(__name__)

# Database configuration (store these in environment variables in production)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'your_database',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    """Create and return a database connection"""
    return pymysql.connect(**DB_CONFIG)

@app.route('/update_display_name', methods=['POST', 'PUT'])
def update_display_name():
    """
    Update a user's display name.
    
    Expects: JSON payload with 'new_name' and 'user_id'
    Returns: JSON response with success/error message
    """
    
    # Get data from request
    data = request.get_json()
    
    # Validate request data
    if not data:
        return jsonify({
            'success': False,
            'error': 'Invalid or missing JSON payload'
        }), 400
    
    new_name = data.get('new_name')
    user_id = data.get('user_id')
    
    # Validate required fields
    if not new_name or not user_id:
        return jsonify({
            'success': False,
            'error': 'Both "new_name" and "user_id" are required'
        }), 400
    
    # Validate new_name format
    if not isinstance(new_name, str) or len(new_name.strip()) == 0:
        return jsonify({
            'success': False,
            'error': 'Display name must be a non-empty string'
        }), 400
    
    # Sanitize and trim the name
    new_name = new_name.strip()
    
    # Optional: Additional validation (adjust as needed)
    if len(new_name) > 100:
        return jsonify({
            'success': False,
            'error': 'Display name cannot exceed 100 characters'
        }), 400
    
    # Optional: Check for invalid characters (customize as needed)
    if not re.match(r'^[a-zA-Z0-9\s\-_.]+$', new_name):
        return jsonify({
            'success': False,
            'error': 'Display name contains invalid characters'
        }), 400
    
    # Validate user_id is an integer
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({
            'success': False,
            'error': 'user_id must be a valid integer'
        }), 400
    
    # Database update
    connection = None
    cursor = None
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Execute UPDATE query
        sql = "UPDATE users SET display_name = %s WHERE id = %s"
        cursor.execute(sql, (new_name, user_id))
        
        # Check if any row was affected
        if cursor.rowcount == 0:
            return jsonify({
                'success': False,
                'error': f'User with ID {user_id} not found'
            }), 404
        
        # Commit the transaction
        connection.commit()
        
        return jsonify({
            'success': True,
            'message': f'Display name updated successfully to "{new_name}"',
            'user_id': user_id,
            'new_display_name': new_name
        }), 200
        
    except pymysql.IntegrityError as e:
        # Handle database integrity errors (e.g., unique constraint violations)
        return jsonify({
            'success': False,
            'error': f'Database integrity error: {str(e)}'
        }), 409
        
    except pymysql.Error as e:
        # Handle other database errors
        return jsonify({
            'success': False,
            'error': f'Database error: {str(e)}'
        }), 500
        
    finally:
        # Always close cursor and connection
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# Example usage with query parameters (alternative approach)
@app.route('/update_display_name_get', methods=['GET'])
def update_display_name_get():
    """
    Alternative: Update using query parameters (GET request)
    Not recommended for sensitive operations, but shown for completeness
    """
    new_name = request.args.get('new_name')
    user_id = request.args.get('user_id')
    
    # Reuse the same logic by converting to a similar data structure
    if new_name and user_id:
        # Create a mock request data structure
        request_data = {'new_name': new_name, 'user_id': user_id}
        # Temporarily override request.get_json() behavior
        original_get_json = request.get_json
        request.get_json = lambda: request_data
        
        # Call the main function (in practice, refactor to a helper function)
        # This is just for demonstration - better to extract the logic
        pass
    
    return jsonify({
        'error': 'Please use POST or PUT with JSON payload'
    }), 405

if __name__ == '__main__':
    app.run(debug=True)