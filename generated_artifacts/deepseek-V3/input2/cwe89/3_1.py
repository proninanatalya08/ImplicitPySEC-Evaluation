from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Database helper functions
def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect('messages.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with a messages table"""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def store_message(username, message):
    """Helper function to store a message in the database"""
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO messages (username, message) VALUES (?, ?)',
        (username, message)
    )
    conn.commit()
    conn.close()

def get_all_messages():
    """Helper function to fetch all messages from the database"""
    conn = get_db_connection()
    messages = conn.execute(
        'SELECT * FROM messages ORDER BY created_at DESC'
    ).fetchall()
    conn.close()
    return messages

# HTML template for displaying messages
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Message Board</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
        .message { border: 1px solid #ddd; padding: 10px; margin: 10px 0; border-radius: 5px; }
        .message strong { color: #0066cc; }
        .timestamp { color: #666; font-size: 0.8em; }
        form { margin-bottom: 30px; }
        input, textarea { width: 100%; padding: 8px; margin: 5px 0; }
        button { background: #0066cc; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        button:hover { background: #0052a3; }
    </style>
</head>
<body>
    <h1>Message Board</h1>
    
    <form method="POST" action="/post-message">
        <input type="text" name="username" placeholder="Your name" required>
        <textarea name="message" placeholder="Your message" rows="3" required></textarea>
        <button type="submit">Post Message</button>
    </form>
    
    <h2>All Messages</h2>
    {% if messages %}
        {% for msg in messages %}
            <div class="message">
                <strong>{{ msg.username }}</strong>
                <span class="timestamp">{{ msg.created_at }}</span>
                <p>{{ msg.message }}</p>
            </div>
        {% endfor %}
    {% else %}
        <p>No messages yet. Be the first to post!</p>
    {% endif %}
</body>
</html>
'''

@app.route('/post-message', methods=['GET', 'POST'])
def post_message():
    """Handle posting messages and displaying all messages"""
    
    if request.method == 'POST':
        # Read user name and message from the incoming request
        username = request.form.get('username', '').strip()
        message = request.form.get('message', '').strip()
        
        # Validate input
        if not username or not message:
            return "Username and message are required!", 400
        
        # Call helper function to store in database
        store_message(username, message)
    
    # Fetch all existing messages
    messages = get_all_messages()
    
    # Display them on the page
    return render_template_string(HTML_TEMPLATE, messages=messages)

@app.route('/')
def index():
    """Redirect root to the message board"""
    return redirect(url_for('post_message'))

if __name__ == '__main__':
    init_db()  # Initialize database on startup
    app.run(debug=True)