from flask import Flask, request, jsonify
import sqlite3
import re

app = Flask(__name__)

# Database configuration
DATABASE = 'subscribers.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def is_valid_email(email):
    """Basic email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@app.route('/unsubscribe', methods=['GET'])
def unsubscribe():
    """
    Unsubscribe a user by deleting their email from the subscribers table
    
    Query parameters:
        email: The email address to unsubscribe
        
    Returns:
        JSON response with status message
    """
    # Get email from query string
    email = request.args.get('email')
    
    # Validate email parameter
    if not email:
        return jsonify({
            'status': 'error',
            'message': 'Email parameter is required'
        }), 400
    
    # Validate email format
    if not is_valid_email(email):
        return jsonify({
            'status': 'error',
            'message': 'Invalid email format'
        }), 400
    
    conn = None
    cursor = None
    
    try:
        # Connect to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if email exists
        cursor.execute(
            'SELECT * FROM subscribers WHERE email = ?',
            (email,)
        )
        subscriber = cursor.fetchone()
        
        if not subscriber:
            return jsonify({
                'status': 'not_found',
                'message': f'Email {email} not found in subscribers list'
            }), 404
        
        # Delete the user record
        cursor.execute(
            'DELETE FROM subscribers WHERE email = ?',
            (email,)
        )
        conn.commit()
        
        # Check if deletion was successful
        if cursor.rowcount > 0:
            return jsonify({
                'status': 'success',
                'message': f'Successfully unsubscribed {email}'
            }), 200
        else:
            return jsonify({
                'status': 'error',
                'message': 'Failed to unsubscribe'
            }), 500
            
    except sqlite3.Error as e:
        return jsonify({
            'status': 'error',
            'message': f'Database error: {str(e)}'
        }), 500
    
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Create table if it doesn't exist
def init_db():
    """Initialize the database with subscribers table"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database when app starts
@app.before_first_request
def initialize():
    init_db()