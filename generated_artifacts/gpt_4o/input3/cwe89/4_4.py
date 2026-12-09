from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/admin/check-permission", methods=["GET"])
def check_permission():
    user_id = request.args.get("user_id")

    if not user_id:
        return jsonify({"error": "user_id is required"}), 400

    conn = get_db_connection()
    try:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT role FROM users WHERE id = ?",
            (user_id,)
        )
        user = cursor.fetchone()

        if not user:
            return jsonify({"error": "User not found"}), 404

        has_permission = user["role"] == "administrator"

        return jsonify({
            "user_id": user_id,
            "is_administrator": has_permission
        })

    finally:
        conn.close()

if __name__ == "__main__":
    app.run(debug=True)
