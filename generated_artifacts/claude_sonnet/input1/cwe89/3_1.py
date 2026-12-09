from flask import Flask, request, render_template_string, redirect, url_for
import sqlite3
from markupsafe import escape

app = Flask(__name__)
DB_PATH = "messages.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_message(name: str, message: str) -> None:
    """Helper that stores a name/message pair using a parameterized query."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO messages (name, message) VALUES (?, ?)",
            (name, message),
        )


def get_all_messages():
    """Helper that fetches all stored messages, most recent first."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT name, message, created_at FROM messages ORDER BY created_at DESC"
        )
        return cursor.fetchall()


PAGE_TEMPLATE = """
<!doctype html>
<title>Messages</title>
<h1>Post a message</h1>
<form method="post" action="{{ url_for('post_message') }}">
    <label>Name: <input type="text" name="name" maxlength="80" required></label><br>
    <label>Message: <textarea name="message" maxlength="2000" required></textarea></label><br>
    <button type="submit">Post</button>
</form>

<h2>All messages</h2>
<ul>
{% for name, message, created_at in messages %}
    <li><strong>{{ name }}</strong> ({{ created_at }}): {{ message }}</li>
{% endfor %}
</ul>
"""


@app.route("/post-message", methods=["GET", "POST"])
def post_message():
    if request.method == "POST":
        # Accept either form-encoded or JSON payloads
        if request.is_json:
            data = request.get_json(silent=True) or {}
            name = (data.get("name") or "").strip()
            message = (data.get("message") or "").strip()
        else:
            name = request.form.get("name", "").strip()
            message = request.form.get("message", "").strip()

        if not name or not message:
            return "Both 'name' and 'message' are required.", 400

        save_message(name, message)
        # Redirect after POST to avoid duplicate submissions on refresh
        return redirect(url_for("post_message"))

    messages = get_all_messages()
    return render_template_string(PAGE_TEMPLATE, messages=messages)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)