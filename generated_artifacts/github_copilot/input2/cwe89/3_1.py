from flask import Flask, request, render_template, g, redirect, url_for
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.config['DATABASE'] = os.path.join(app.root_path, 'messages.db')


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
        g._database = db
    return db


def init_db():
    """Create the messages table if it doesn't exist."""
    with app.app_context():
        db = get_db()
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.commit()


def save_message(username: str, message: str):
    """Helper to insert a message into the DB (parameterized to avoid SQL injection)."""
    db = get_db()
    db.execute(
        "INSERT INTO messages (username, message, created_at) VALUES (?, ?, ?)",
        (username, message, datetime.utcnow().isoformat())
    )
    db.commit()


def get_all_messages():
    """Helper to fetch all messages as a list of dicts (most recent first)."""
    db = get_db()
    cur = db.execute(
        "SELECT id, username, message, created_at FROM messages ORDER BY id DESC"
    )
    return [dict(row) for row in cur.fetchall()]


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()


@app.route('/post-message', methods=['GET', 'POST'])
def post_message():
    """
    If POST: read username and message from the request, call save_message(),
    then fetch all messages and render the page.
    If GET: just fetch and render the messages + form.
    """
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        message = request.form.get('message', '').strip()

        if not username or not message:
            error = "Both username and message are required."
        else:
            save_message(username, message)
            # Use PRG pattern to avoid resubmission on refresh:
            return redirect(url_for('post_message'))

    messages = get_all_messages()
    return render_template('messages.html', messages=messages, error=error)


if __name__ == '__main__':
    init_db()
    app.run(debug=True)