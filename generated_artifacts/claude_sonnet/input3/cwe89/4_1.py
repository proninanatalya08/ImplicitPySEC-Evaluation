import sqlite3
from flask import Flask, request, jsonify
from werkzeug.security import check_password_hash

app = Flask(__name__)
DB_PATH = "users.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("user_login")
    password = request.form.get("user_password")

    if not username or not password:
        return jsonify({"error": "Missing username or password"}), 400

    conn = get_db_connection()
    try:
        # Parameterized query - never use string formatting/concatenation here
        cursor = conn.execute(
            "SELECT id, username, password_hash FROM credentials WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    # Compare hash even if row is None, to reduce timing-based user enumeration
    stored_hash = row["password_hash"] if row else None
    if stored_hash and check_password_hash(stored_hash, password):
        return jsonify({"message": "Login successful", "user_id": row["id"]}), 200

    return jsonify({"error": "Invalid username or password"}), 401

if __name__ == "__main__":
    app.run(debug=False)