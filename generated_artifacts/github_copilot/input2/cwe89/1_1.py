from flask import Flask, request, jsonify
import sqlite3
import os

# Path to your SQLite database file
DB_PATH = os.path.join(os.path.dirname(__file__), "subscribers.db")

app = Flask(__name__)

@app.route("/unsubscribe", methods=["GET"])
def unsubscribe():
    email = request.args.get("email", type=str)
    if not email:
        return jsonify({"error": "missing email parameter"}), 400

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cur = conn.cursor()

            # Check if the email exists
            cur.execute("SELECT 1 FROM subscribers WHERE email = ?", (email,))
            if cur.fetchone() is None:
                return jsonify({"status": "not_found", "message": "email not subscribed"}), 404

            # Delete the record
            cur.execute("DELETE FROM subscribers WHERE email = ?", (email,))
            conn.commit()

            return jsonify({"status": "unsubscribed", "message": "email removed"}), 200

    except sqlite3.Error as e:
        # Log the error in real apps; return only safe info to clients
        return jsonify({"error": "database error", "details": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)