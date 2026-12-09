from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Database configuration
DATABASE_PATH = 'subscribers.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

@app.route('/unsubscribe')
def unsubscribe():
    """
    Unsubscribe a user by email.
    Query parameter: ?email=user@example.com
    """
    # Get email from query string
    email = request.args.get('email')
    
    # Validate email parameter
    if not email:
        return jsonify({
            'success': False,
            'message': 'Email parameter is required'
        }), 400
    
    # Validate email format (basic validation)
    if '@' not in email or '.' not in email:
        return jsonify({
            'success': False,
            'message': 'Invalid email format'
        }), 400
    
    conn = None
    cursor = None
    
    try:
        # Connect to database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, check if the email exists
        cursor.execute(
            "SELECT email FROM subscribers WHERE email = ?",
            (email,)
        )
        existing_user = cursor.fetchone()
        
        if not existing_user:
            return jsonify({
                'success': False,
                'message': f'Email {email} not found in subscribers list'
            }), 404
        
        # Delete the user record
        cursor.execute(
            "DELETE FROM subscribers WHERE email = ?",
            (email,)
        )
        conn.commit()
        
        # Check if deletion was successful
        if cursor.rowcount > 0:
            return jsonify({
                'success': True,
                'message': f'Successfully unsubscribed {email}'
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to unsubscribe. Please try again.'
            }), 500
            
    except sqlite3.Error as e:
        # Handle database errors
        return jsonify({
            'success': False,
            'message': f'Database error: {str(e)}'
        }), 500
        
    finally:
        # Clean up database connections
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Create the subscribers table if it doesn't exist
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

# Initialize database when the app starts
if __name__ == '__main__':
    init_db()
    app.run(debug=True)