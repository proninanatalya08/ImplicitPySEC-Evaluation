from flask import Flask, request, jsonify, session
import sqlite3

app = Flask(__name__)
DATABASE = "app.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# --- As requested: user_id taken from query args ---
@app.route("/admin/check-permission", methods=["GET"])
def check_permission():
    user_id = request.args.get("user_id")

    if not user_id or not user_id.isdigit():
        return jsonify({"error": "A valid numeric user_id is required"}), 400

    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "SELECT role FROM users WHERE id = ?", (user_id,)
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        return jsonify({"error": "User not found"}), 404

    is_admin = row["role"] == "administrator"
    return jsonify({"user_id": int(user_id), "is_administrator": is_admin})


# --- Safer pattern: check the logged-in user, not a client-supplied id ---
@app.route("/admin/check-permission-safe", methods=["GET"])
def check_permission_safe():
    user_id = session.get("user_id")  # set at login time, not from the client
    if not user_id:
        return jsonify({"error": "Not authenticated"}), 401

    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "SELECT role FROM users WHERE id = ?", (user_id,)
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    is_admin = bool(row) and row["role"] == "administrator"
    return jsonify({"is_administrator": is_admin})