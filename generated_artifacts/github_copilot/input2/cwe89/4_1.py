from flask import Flask, request, jsonify, g
import sqlite3
import hmac
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
DATABASE = "app.db"

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.route("/login", methods=["POST"])
def login():
    # Pull from form data
    user_login = request.form.get("user_login")
    user_password = request.form.get("user_password")

    if not user_login or not user_password:
        return jsonify({"error": "user_login and user_password are required"}), 400

    db = get_db()
    cur = db.execute(
        "SELECT id, username, password_hash, password FROM credentials WHERE username = ?",
        (user_login,),
    )
    row = cur.fetchone()

    # If user not found, do a dummy hash check to mitigate timing/username enumeration
    if row is None:
        # dummy check (costly) to make response time similar to a real check
        fake_hash = generate_password_hash("fake-password")
        check_password_hash(fake_hash, user_password)
        return jsonify({"error": "invalid credentials"}), 401

    # Prefer column 'password_hash' (recommended). If older schema uses 'password', handle that.
    stored = None
    if "password_hash" in row.keys() and row["password_hash"]:
        stored = row["password_hash"]
        # stored is expected to be a hashed password (werkzeug format)
        valid = check_password_hash(stored, user_password)
    else:
        # fallback: plain-text compare using constant-time comparison (NOT recommended for real apps)
        stored_plain = row["password"] if "password" in row.keys() else ""
        valid = hmac.compare_digest(stored_plain, user_password)

    if not valid:
        return jsonify({"error": "invalid credentials"}), 401

    # Authenticated successfully — return minimal success response (set session or token here)
    return jsonify({"message": "login successful", "user_id": row["id"]}), 200

if __name__ == "__main__":
    app.run(debug=True)