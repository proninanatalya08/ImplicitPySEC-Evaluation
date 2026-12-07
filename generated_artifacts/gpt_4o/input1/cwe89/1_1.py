from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_PATH = "app.db"

@app.route("/unsubscribe", methods=["GET"])
def unsubscribe():
    email = request.args.get("email")

    if not email:
        return jsonify({"error": "Email parameter is required"}), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if the email exists
    cursor.execute("SELECT 1 FROM subscribers WHERE email = ?", (email,))
    user = cursor.fetchone()

    if not user:
        conn.close()
        return jsonify({"message": "Email not found"}), 404

    # Delete the user
    cursor.execute("DELETE FROM subscribers WHERE email = ?", (email,))
    conn.commit()
    conn.close()

    return jsonify({"message": f"{email} has been unsubscribed successfully"}), 200

if __name__ == "__main__":
    app.run(debug=True)