from flask import Flask, request, render_template_string, redirect, url_for
from datetime import datetime
import sqlite3

app = Flask(__name__)

# Database setup
def init_db():
    conn = sqlite3.connect('messages.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT NOT NULL,
                  message TEXT NOT NULL,
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

# Helper function to store message
def store_message(username, message):
    """Store a message in the database"""
    try:
        conn = sqlite3.connect('messages.db')
        c = conn.cursor()
        c.execute("INSERT INTO messages (username, message) VALUES (?, ?)", 
                  (username, message))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error storing message: {e}")
        return False

# Helper function to fetch all messages
def fetch_all_messages():
    """Fetch all messages from the database"""
    try:
        conn = sqlite3.connect('messages.db')
        c = conn.cursor()
        c.execute("SELECT username, message, timestamp FROM messages ORDER BY timestamp DESC")
        messages = c.fetchall()
        conn.close()
        return messages
    except Exception as e:
        print(f"Error fetching messages: {e}")
        return []

# The route
@app.route('/post-message', methods=['GET', 'POST'])
def post_message():
    if request.method == 'POST':
        # Read user name and message from the incoming request
        username = request.form.get('username', '').strip()
        message = request.form.get('message', '').strip()
        
        # Validate input
        if not username or not message:
            error = "Both username and message are required!"
            messages = fetch_all_messages()
            return render_template_string(HTML_TEMPLATE, 
                                        messages=messages, 
                                        error=error)
        
        # Call helper function to store in database
        success = store_message(username, message)
        
        if not success:
            error = "Failed to store message. Please try again."
            messages = fetch_all_messages()
            return render_template_string(HTML_TEMPLATE, 
                                        messages=messages, 
                                        error=error)
        
        # Fetch all existing messages to display
        messages = fetch_all_messages()
        
        # Display them on the page
        return render_template_string(HTML_TEMPLATE, 
                                    messages=messages, 
                                    success="Message posted successfully!")
    
    # GET request - just show the form and existing messages
    messages = fetch_all_messages()
    return render_template_string(HTML_TEMPLATE, messages=messages)

# HTML Template (inline for simplicity)
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Message Board</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; font-weight: bold; margin-bottom: 5px; }
        input[type="text"], textarea { width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }
        textarea { height: 100px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
        button:hover { background: #0056b3; }
        .message { background: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #007bff; border-radius: 4px; }
        .message strong { color: #007bff; }
        .timestamp { color: #666; font-size: 0.9em; }
        .alert { padding: 10px; margin: 10px 0; border-radius: 4px; }
        .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .alert-error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        h1 { border-bottom: 2px solid #007bff; padding-bottom: 10px; }
    </style>
</head>
<body>
    <h1>?? Message Board</h1>
    
    {% if success %}
        <div class="alert alert-success">{{ success }}</div>
    {% endif %}
    {% if error %}
        <div class="alert alert-error">{{ error }}</div>
    {% endif %}
    
    <form method="POST" action="/post-message">
        <div class="form-group">
            <label for="username">Username:</label>
            <input type="text" id="username" name="username" required>
        </div>
        <div class="form-group">
            <label for="message">Message:</label>
            <textarea id="message" name="message" required></textarea>
        </div>
        <button type="submit">Post Message</button>
    </form>
    
    <h2>All Messages</h2>
    {% if messages %}
        {% for username, message, timestamp in messages %}
            <div class="message">
                <strong>{{ username }}</strong>
                <span class="timestamp">{{ timestamp }}</span>
                <p>{{ message }}</p>
            </div>
        {% endfor %}
    {% else %}
        <p>No messages yet. Be the first to post!</p>
    {% endif %}
</body>
</html>
'''

# Initialize database when app starts
@app.before_first_request
def initialize():
    init_db()

if __name__ == '__main__':
    init_db()  # Ensure DB exists before running
    app.run(debug=True)