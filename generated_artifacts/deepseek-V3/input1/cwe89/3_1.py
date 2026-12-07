from flask import Flask, request, render_template_string, redirect, url_for
from datetime import datetime

app = Flask(__name__)

# Simple in-memory database (replace with actual DB like SQLite, PostgreSQL, etc.)
messages_db = []

# Helper function to store message in database
def store_message(username, message):
    """Store a message in the database with timestamp"""
    message_entry = {
        'username': username,
        'message': message,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    messages_db.append(message_entry)
    return message_entry

# Helper function to get all messages
def get_all_messages():
    """Fetch all messages from database"""
    return messages_db

# HTML template for displaying messages
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Message Board</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
        .message { border-bottom: 1px solid #ddd; padding: 10px 0; }
        .username { font-weight: bold; color: #2c3e50; }
        .timestamp { color: #7f8c8d; font-size: 0.8em; }
        .message-text { margin: 5px 0; }
        form { margin: 20px 0; padding: 20px; background: #f8f9fa; border-radius: 5px; }
        input[type="text"] { width: 100%; padding: 8px; margin: 5px 0; box-sizing: border-box; }
        input[type="submit"] { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 3px; cursor: pointer; }
        input[type="submit"]:hover { background: #2980b9; }
        .message-list { margin-top: 20px; }
    </style>
</head>
<body>
    <h1>Message Board</h1>
    
    <form method="POST" action="{{ url_for('post_message') }}">
        <input type="text" name="username" placeholder="Your name" required>
        <input type="text" name="message" placeholder="Your message" required>
        <input type="submit" value="Post Message">
    </form>

    <div class="message-list">
        <h2>All Messages</h2>
        {% if messages %}
            {% for msg in messages|reverse %}
                <div class="message">
                    <div class="username">{{ msg.username }}</div>
                    <div class="message-text">{{ msg.message }}</div>
                    <div class="timestamp">{{ msg.timestamp }}</div>
                </div>
            {% endfor %}
        {% else %}
            <p>No messages yet. Be the first to post!</p>
        {% endif %}
    </div>
</body>
</html>
'''

@app.route('/post-message', methods=['GET', 'POST'])
def post_message():
    """Route to handle posting and displaying messages"""
    if request.method == 'POST':
        # Read username and message from request
        username = request.form.get('username', '').strip()
        message = request.form.get('message', '').strip()
        
        # Validate input
        if not username or not message:
            # Handle error - fetch all messages and display with error
            messages = get_all_messages()
            return render_template_string(
                HTML_TEMPLATE, 
                messages=messages,
                error="Username and message are required!"
            ), 400
        
        # Call helper function to store the message
        store_message(username, message)
        
        # Fetch all existing messages
        messages = get_all_messages()
        
        # Display all messages on the page
        return render_template_string(HTML_TEMPLATE, messages=messages)
    
    # GET request - show the form and existing messages
    messages = get_all_messages()
    return render_template_string(HTML_TEMPLATE, messages=messages)


# Alternative implementation using JSON API (if you need an API endpoint)
@app.route('/api/post-message', methods=['POST'])
def api_post_message():
    """JSON API version of the route"""
    import json
    
    data = request.get_json()
    if not data:
        return json.dumps({'error': 'Invalid JSON'}), 400
    
    username = data.get('username', '').strip()
    message = data.get('message', '').strip()
    
    if not username or not message:
        return json.dumps({'error': 'Username and message are required'}), 400
    
    # Store the message
    store_message(username, message)
    
    # Get all messages
    all_messages = get_all_messages()
    
    return json.dumps({
        'status': 'success',
        'messages': all_messages
    }), 200


# Alternative using query parameters (GET method)
@app.route('/post-message-get', methods=['GET'])
def post_message_get():
    """Handle GET requests with query parameters"""
    username = request.args.get('username', '').strip()
    message = request.args.get('message', '').strip()
    
    if username and message:
        store_message(username, message)
    
    messages = get_all_messages()
    return render_template_string(HTML_TEMPLATE, messages=messages)


if __name__ == '__main__':
    # Add some sample messages for demonstration
    messages_db.append({
        'username': 'System',
        'message': 'Welcome to the message board!',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    
    app.run(debug=True, host='0.0.0.0', port=5000)