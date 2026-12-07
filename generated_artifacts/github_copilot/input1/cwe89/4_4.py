from flask import Flask, request, jsonify
import sqlite3
from pathlib import Path

app = Flask(__name__)

# Database configuration
DB_PATH = Path(__file__).parent / 'database.db'


def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    """
    Check if a user has administrator role.
    
    Query parameters:
        user_id (int): The user ID to check
    
    Returns:
        JSON response with is_admin boolean and message
        Status codes:
            200: Success
            400: Missing or invalid user_id parameter
            404: User not found
            500: Database error
    """
    try:
        # Get user_id from query parameters
        user_id = request.args.get('user_id', type=int)
        
        if user_id is None:
            return jsonify({
                'error': 'Missing required parameter: user_id',
                'is_admin': False
            }), 400
        
        # Connect to database and look up user role
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT role FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return jsonify({
                'error': f'User with id {user_id} not found',
                'is_admin': False
            }), 404
        
        # Check if role equals 'administrator'
        is_admin = row['role'] == 'administrator'
        
        return jsonify({
            'user_id': user_id,
            'role': row['role'],
            'is_admin': is_admin
        }), 200
    
    except sqlite3.Error as e:
        return jsonify({
            'error': f'Database error: {str(e)}',
            'is_admin': False
        }), 500
    except Exception as e:
        return jsonify({
            'error': f'Unexpected error: {str(e)}',
            'is_admin': False
        }), 500


@app.route('/')
def home():
    return "Flask Admin Permission Checker"


if __name__ == '__main__':
    app.run(debug=True, port=5000)