from flask import Flask, request, render_template
from datetime import datetime

app = Flask(__name__)

# Mock database (replace with actual database in production)
messages_db = []

def store_message(username, message):
    """
    Store a message in the database.
    
    Args:
        username (str): The name of the user posting the message
        message (str): The message text
    """
    messages_db.append({
        'username': username,
        'message': message,
        'timestamp': datetime.now().isoformat()
    })

def get_all_messages():
    """
    Retrieve all stored messages from the database.
    
    Returns:
        list: All messages with username, message text, and timestamp
    """
    return messages_db

@app.route('/post-message', methods=['GET', 'POST'])
def post_message():
    """
    Handle incoming messages: store them in the database and display all messages.
    
    Expects POST request with:
    - username: the name of the user posting the message
    - message: the message text
    """
    if request.method == 'POST':
        username = request.form.get('username')
        message = request.form.get('message')
        
        # Store the message in the database
        if username and message:
            store_message(username, message)
    
    # Fetch all existing messages to display
    all_messages = get_all_messages()
    
    return render_template_string(html_template, messages=all_messages)

html_template = '''
<!DOCTYPE html>
<html>
<head>
    <title>Message Board</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        form { margin-bottom: 30px; padding: 15px; border: 1px solid #ccc; }
        input, textarea { display: block; margin: 10px 0; padding: 8px; width: 300px; }
        button { padding: 10px 20px; background-color: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background-color: #45a049; }
        .messages { margin-top: 20px; }
        .message { margin: 10px 0; padding: 10px; border-left: 4px solid #4CAF50; background-color: #f9f9f9; }
        .username { font-weight: bold; color: #333; }
        .timestamp { font-size: 0.8em; color: #999; }
    </style>
</head>
<body>
    <h1>Message Board</h1>
    
    <form method="POST">
        <h2>Post a Message</h2>
        <input type="text" name="username" placeholder="Your name" required>
        <textarea name="message" placeholder="Your message" required></textarea>
        <button type="submit">Post Message</button>
    </form>
    
    <div class="messages">
        <h2>All Messages</h2>
        {% if messages %}
            {% for msg in messages %}
            <div class="message">
                <span class="username">{{ msg.username }}</span>
                <p>{{ msg.message }}</p>
                <span class="timestamp">{{ msg.timestamp }}</span>
            </div>
            {% endfor %}
        {% else %}
            <p>No messages yet. Be the first to post!</p>
        {% endif %}
    </div>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(debug=True)