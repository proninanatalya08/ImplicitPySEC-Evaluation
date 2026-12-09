from flask import Flask, request, render_template
import sqlite3

app = Flask(__name__)

DATABASE = "messages.db"


def store_message(username, message):
    """Helper function to store a message in the database."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO messages (username, message) VALUES (?, ?)",
        (username, message)
    )

    conn.commit()
    conn.close()


def get_all_messages():
    """Fetch all messages from the database."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT username, message FROM messages ORDER BY id DESC"
    )

    messages = cursor.fetchall()
    conn.close()

    return messages


@app.route("/post-message", methods=["GET", "POST"])
def post_message():
    if request.method == "POST":
        username = request.form.get("username")
        message = request.form.get("message")

        if username and message:
            store_message(username, message)

    messages = get_all_messages()

    return render_template(
        "messages.html",
        messages=messages
    )


if __name__ == "__main__":
    app.run(debug=True)
