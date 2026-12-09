from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Database configuration
DATABASE_PATH = 'subscribers.db'

def get_db_connection():
    """Create a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

@app.route('/unsubscribe', methods=['GET'])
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
    
    # Basic email validation (optional but recommended)
    if '@' not in email or '.' not in email:
        return jsonify({
            'success': False,
            'message': 'Invalid email format'
        }), 400
    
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
            conn.close()
            return jsonify({
                'success': False,
                'message': 'Email not found in subscribers list'
            }), 404
        
        # Delete the subscriber
        cursor.execute(
            'DELETE FROM subscribers WHERE email = ?',
            (email,)
        )
        conn.commit()
        
        # Check if deletion was successful
        if cursor.rowcount > 0:
            conn.close()
            return jsonify({
                'success': True,
                'message': f'Successfully unsubscribed {email}'
            }), 200
        else:
            conn.close()
            return jsonify({
                'success': False,
                'message': 'Failed to unsubscribe'
            }), 500
            
    except sqlite3.Error as e:
        # Handle database errors
        return jsonify({
            'success': False,
            'message': f'Database error: {str(e)}'
        }), 500
    except Exception as e:
        # Handle other errors
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        }), 500
    finally:
        # Ensure connection is closed
        if 'conn' in locals():
            conn.close()

# Optional: Helper function to create the subscribers table
def init_db():
    """Initialize the database with subscribers table."""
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

# Uncomment to initialize database when app starts
# init_db()

if __name__ == '__main__':
    app.run(debug=True)
