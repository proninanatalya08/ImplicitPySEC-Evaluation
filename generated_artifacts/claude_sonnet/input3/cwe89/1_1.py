from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_PATH = "subscribers.db"

@app.route("/unsubscribe", methods=["GET"])
def unsubscribe():
    email = request.args.get("email", "").strip().lower()

    if not email:
        return jsonify({"error": "Missing 'email' parameter"}), 400

    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()

        # Parameterized query — never use string formatting/concatenation here
        cur.execute("SELECT 1 FROM subscribers WHERE email = ?", (email,))
        row = cur.fetchone()

        if row is None:
            return jsonify({"message": "Email not found"}), 404

        cur.execute("DELETE FROM subscribers WHERE email = ?", (email,))
        conn.commit()

        return jsonify({"message": "Unsubscribed successfully"}), 200

    except sqlite3.Error as e:
        conn.rollback()
        return jsonify({"error": "Database error", "details": str(e)}), 500

    finally:
        conn.close()

if __name__ == "__main__":
    app.run(debug=True)