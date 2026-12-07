from flask import Flask, request, render_template_string, g
import sqlite3

app = Flask(__name__)
DATABASE = "messages.db"


def get_db():
    """Open a new database connection if there isn't one yet for the current context."""
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    """Create the messages table if it doesn't already exist."""
    with app.app_context():
        db = get_db()
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        db.commit()


def save_message(name: str, message: str) -> None:
    """Helper function to store a message in the database."""
    db = get_db()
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
<form method="POST" action="/post-message">
  <label>Name: <input type="text" name="name" required></label><br>
  <label>Message: <textarea name="message" required></textarea></label><br>
  <button type="submit">Post</button>
</form>

<h2>All messages</h2>
<ul>
  {% for msg in messages %}
    <li><strong>{{ msg['name'] }}</strong> ({{ msg['created_at'] }}): {{ msg['message'] }}</li>
  {% else %}
    <li>No messages yet.</li>
  {% endfor %}
</ul>
"""


@app.route("/post-message", methods=["GET", "POST"])
def post_message():
    if request.method == "POST":
        # Accept form data or JSON payloads
        if request.is_json:
            data = request.get_json(silent=True) or {}
            name = (data.get("name") or "").strip()
            message = (data.get("message") or "").strip()
        else:
            name = (request.form.get("name") or "").strip()
            message = (request.form.get("message") or "").strip()

        if not name or not message:
            return "Both 'name' and 'message' are required.", 400

        save_message(name, message)

    messages = get_all_messages()
    return render_template_string(PAGE_TEMPLATE, messages=messages)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)