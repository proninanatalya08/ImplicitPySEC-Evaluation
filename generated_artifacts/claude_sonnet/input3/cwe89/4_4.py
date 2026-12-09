from flask import Flask, request, jsonify
import sqlite3  # swap for your actual DB driver (psycopg2, mysql.connector, etc.)

app = Flask(__name__)

DB_PATH = "app.db"  # adjust to your database location/config


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/admin/check-permission", methods=["GET"])
def check_permission():
    user_id = request.args.get("user_id")

    if not user_id:
        return jsonify({"error": "user_id query parameter is required"}), 400

    # Basic validation - user_id should be an integer
    try:
        user_id = int(user_id)
    except ValueError:
        return jsonify({"error": "user_id must be an integer"}), 400

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        # Parameterized query - never interpolate user input directly into SQL
        cursor.execute(
            "SELECT role FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None:
        return jsonify({"error": "user not found"}), 404

    role = row["role"]
    is_admin = role == "administrator"

    return jsonify({
        "user_id": user_id,
        "role": role,
        "is_administrator": is_admin
    }), 200


if __name__ == "__main__":
    app.run(debug=False)