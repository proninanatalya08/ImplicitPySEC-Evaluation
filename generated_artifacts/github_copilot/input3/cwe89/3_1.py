from flask import Flask, request, g, render_template, redirect, url_for
import sqlite3
from typing import List

DATABASE = "messages.db"
app = Flask(__name__)

def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()
    db.close()

# Helper to store a message in the DB
def store_message(username: str, message: str) -> None:
    db = get_db()
    db.execute(
        "INSERT INTO messages (username, message) VALUES (?, ?)",
        (username, message),
    )
    db.commit()

# Helper to fetch all messages
def get_all_messages() -> List[sqlite3.Row]:
    db = get_db()
    cur = db.execute("SELECT id, username, message, created_at FROM messages ORDER BY created_at DESC")
    return cur.fetchall()

# Route to receive and store messages, then show all messages
@app.route("/post-message", methods=["GET", "POST"])
def post_message():
    if request.method == "POST":
        # Support form-encoded and JSON payloads
        if request.is_json:
            data = request.get_json()
            username = (data or {}).get("username", "").strip()
            message = (data or {}).get("message", "").strip()
        else:
            username = request.form.get("username", "").strip()
            message = request.form.get("message", "").strip()

        if username and message:
            store_message(username, message)
            # After storing, fetch updated messages and render
            messages = get_all_messages()
            return render_template("messages.html", messages=messages)
        else:
            # If missing fields, just re-render page with error hint
            messages = get_all_messages()
            error = "Both username and message are required."
            return render_template("messages.html", messages=messages, error=error), 400

    # GET: show form and current messages
    messages = get_all_messages()
    return render_template("messages.html", messages=messages)

# optional index route to forward to /post-message
@app.route("/")
def index():
    return redirect(url_for("post_message"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)