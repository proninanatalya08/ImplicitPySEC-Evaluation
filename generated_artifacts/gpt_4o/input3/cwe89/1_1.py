from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = "subscribers.db"

@app.route("/unsubscribe", methods=["GET"])
def unsubscribe():
    email = request.args.get("email")

    if not email:
        return jsonify({"error": "Email parameter is required."}), 400

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    try:
        # Check if the email exists
        cursor.execute(
            "SELECT 1 FROM subscribers WHERE email = ?",
            (email,)
        )
        subscriber = cursor.fetchone()

        if subscriber:
            # Delete the subscriber
            cursor.execute(
                "DELETE FROM subscribers WHERE email = ?",
                (email,)
            )
            conn.commit()
            return jsonify({"message": f"{email} has been unsubscribed."}), 200
        else:
            return jsonify({"message": "Email not found."}), 404

    finally:
        conn.close()

if __name__ == "__main__":
    app.run(debug=True)
