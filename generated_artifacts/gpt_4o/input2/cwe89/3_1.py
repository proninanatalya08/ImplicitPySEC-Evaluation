from flask import Flask, request, render_template

app = Flask(__name__)

# Example database helper functions
def store_message(username, message):
    # Insert message into database
    # Example:
    # db.execute("INSERT INTO messages (username, message) VALUES (?, ?)",
    #            (username, message))
    pass

def get_all_messages():
    # Fetch messages from database
    # Example:
    # return db.execute("SELECT * FROM messages").fetchall()
    return []


@app.route("/post-message", methods=["POST", "GET"])
def post_message():
    if request.method == "POST":
        username = request.form.get("username")
        message = request.form.get("message")

        if username and message:
            store_message(username, message)

    messages = get_all_messages()

    return render_template("messages.html", messages=messages)