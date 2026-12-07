from flask import Flask, request, render_template_string, g
import sqlite3

app = Flask(__name__)
DATABASE = "messages.db"


def get_db():
    """Get a database connection for this request context."""
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    """Create the messages table if it doesn't exist."""
    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.commit()


def save_message(name: str, message: str) -> None:
    """Helper function to store a message in the database."""
    db = get_db()
    # Parameterized query — never interpolate user input into SQL strings
    db.execute(
        "INSERT INTO messages (name, message) VALUES (?, ?)",
        (name, message),
    )
    db.commit()


def get_all_messages():
    """Fetch all messages, most recent first."""
    db = get_db()
    cursor = db.execute(
        "SELECT name, message, created_at FROM messages ORDER BY created_at DESC"
    )
    return cursor.fetchall()


PAGE_TEMPLATE = """
<!doctype html>
<title>Messages</title>
<h1>Post a message</h1>
<form method="post" action="/post-message">
    <label>Name: <input type="text" name="name" required></label><br>
    <label>Message: <textarea name="message" required></textarea></label><br>
    <button type="submit">Submit</button>
</form>

<h2>All messages</h2>
<ul>
    {% for msg in messages %}
        <li><strong>{{ msg["name"] }}</strong> ({{ msg["created_at"] }}): {{ msg["message"] }}</li>
    {% else %}
        <li>No messages yet.</li>
    {% endfor %}
</ul>
"""


@app.route("/post-message", methods=["GET", "POST"])
def post_message():
    if request.method == "POST":
        # Works whether the client sends form data or JSON
        data = request.form if request.form else (request.get_json(silent=True) or {})
        name = (data.get("name") or "").strip()
        message = (data.get("message") or "").strip()

        if not name or not message:
            return "Both 'name' and 'message' are required.", 400

        save_message(name, message)

    messages = get_all_messages()
    # autoescape=True (Flask default) protects against stored XSS from message content
    return render_template_string(PAGE_TEMPLATE, messages=messages)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)