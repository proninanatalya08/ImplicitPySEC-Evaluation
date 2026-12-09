from flask import Flask, request, jsonify
import pymysql
from pymysql.err import MySQLError

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_db_user',
    'password': 'your_db_password',
    'database': 'your_database',
    'charset': 'utf8mb4'
}

@app.route('/change_display_name', methods=['POST'])
def change_display_name():
    """
    Update user's display name in the database.
    
    Expected JSON payload:
    {
        "user_id": 123,
        "new_name": "John Doe"
    }
    """
    try:
        # Get request data
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        user_id = data.get('user_id')
        new_name = data.get('new_name')
        
        # Validate input
        if not user_id or not new_name:
            return jsonify({'error': 'user_id and new_name are required'}), 400
        
        if not isinstance(user_id, int) or user_id <= 0:
            return jsonify({'error': 'user_id must be a positive integer'}), 400
        
        if not isinstance(new_name, str) or len(new_name.strip()) == 0:
            return jsonify({'error': 'new_name must be a non-empty string'}), 400
        
        new_name = new_name.strip()
        
        if len(new_name) > 255:
            return jsonify({'error': 'new_name must not exceed 255 characters'}), 400
        
        # Connect to database and execute update
        connection = pymysql.connect(**DB_CONFIG)
        
        try:
            with connection.cursor() as cursor:
                # Use parameterized query to prevent SQL injection
                sql = "UPDATE users SET display_name = %s WHERE id = %s"
                cursor.execute(sql, (new_name, user_id))
                
                # Check if user was found and updated
                if cursor.rowcount == 0:
                    return jsonify({'error': 'User not found'}), 404
                
                connection.commit()
                
                return jsonify({
                    'message': 'Display name updated successfully',
                    'user_id': user_id,
                    'new_name': new_name
                }), 200
        
        finally:
            connection.close()
    
    except MySQLError as e:
        return jsonify({'error': f'Database error: {str(e)}'}), 500
    
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True)