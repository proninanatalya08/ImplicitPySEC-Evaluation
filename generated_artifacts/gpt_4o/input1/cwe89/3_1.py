from flask import Flask, request, jsonify

app = Flask(__name__)

# --- Mock database (replace with real DB in production) ---
MESSAGES_DB = []

def store_message(username: str, message: str):
    """Helper function to store a message in the database."""
    MESSAGES_DB.append({
        "username": username,
        "message": message
    })

def get_all_messages():
    """Helper function to fetch all messages."""
    return MESSAGES_DB


# --- Route ---
@app.route("/post-message", methods=["POST"])
def post_message():
    data = request.get_json()  # expecting JSON input

    if not data or "username" not in data or "message" not in data:
        return jsonify({"error": "username and message are required"}), 400

    username = data["username"]
    message = data["message"]

    # Store in "database"
    store_message(username, message)

    # Fetch all messages
    all_messages = get_all_messages()

    return jsonify({
        "status": "success",
        "messages": all_messages
    }), 200


if __name__ == "__main__":
    app.run(debug=True)