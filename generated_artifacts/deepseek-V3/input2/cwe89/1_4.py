from flask import Flask, request, jsonify, session
import pymysql
import re
from functools import wraps

app = Flask(__name__)

# Database configuration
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

def login_required(f):
    """Decorator to check if user is logged in"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function

def validate_display_name(name):
    """Validate display name format and length"""
    if not name or not isinstance(name, str):
        return False, "Display name is required and must be a string"
    
    # Trim whitespace
    name = name.strip()
    
    if len(name) < 2:
        return False, "Display name must be at least 2 characters long"
    
    if len(name) > 50:
        return False, "Display name cannot exceed 50 characters"
    
    # Allow letters, numbers, spaces, hyphens, apostrophes, and underscores
    if not re.match(r'^[a-zA-Z0-9\s\-_\']+$', name):
        return False, "Display name contains invalid characters"
    
    return True, name

@app.route('/api/user/update-display-name', methods=['POST'])
@login_required
def update_display_name():
    """
    Update user's display name
    Expected JSON payload: {"new_name": "New Display Name", "user_id": 123}
    """
    try:
        # Get JSON data from request
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Invalid JSON payload'}), 400
        
        new_name = data.get('new_name')
        user_id = data.get('user_id')
        
        # Validate user_id
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid user_id format'}), 400
        
        # Check if user is trying to update their own account
        if session.get('user_id') != user_id:
            return jsonify({'error': 'Permission denied'}), 403
        
        # Validate display name
        is_valid, result = validate_display_name(new_name)
        if not is_valid:
            return jsonify({'error': result}), 400
        
        clean_name = result  # The validated and trimmed name
        
        # Perform database update
        connection = None
        cursor = None
        
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            
            # Check if user exists first (optional but recommended)
            cursor.execute(
                "SELECT id FROM users WHERE id = %s",
                (user_id,)
            )
            user = cursor.fetchone()
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # Check if new name is already taken by another user
            cursor.execute(
                "SELECT id FROM users WHERE display_name = %s AND id != %s",
                (clean_name, user_id)
            )
            existing_user = cursor.fetchone()
            
            if existing_user:
                return jsonify({'error': 'Display name already taken'}), 409
            
            # Update the display name
            cursor.execute(
                "UPDATE users SET display_name = %s, updated_at = NOW() WHERE id = %s",
                (clean_name, user_id)
            )
            
            # Commit the transaction
            connection.commit()
            
            # Return success response
            return jsonify({
                'success': True,
                'message': 'Display name updated successfully',
                'new_display_name': clean_name,
                'user_id': user_id
            }), 200
            
        except pymysql.Error as e:
            # Rollback in case of error
            if connection:
                connection.rollback()
            
            # Log the error (you might want to use a proper logger)
            app.logger.error(f"Database error: {str(e)}")
            
            # Return appropriate error message
            if e.args[0] == 1062:  # Duplicate entry
                return jsonify({'error': 'Display name already taken'}), 409
            else:
                return jsonify({'error': 'Database error occurred'}), 500
        
        finally:
            # Clean up resources
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    except Exception as e:
        app.logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred'}), 500

@app.route('/api/user/update-display-name', methods=['GET'])
def update_display_name_get():
    """Alternative GET method (if needed for testing)"""
    return jsonify({'error': 'Method not allowed. Please use POST.'}), 405