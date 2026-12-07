from flask import Flask, jsonify
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="your_db_user",
        password="your_db_password",
        database="your_database"
    )

@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT 
                profile_slug,
                full_name,
                bio,
                location,
                website
            FROM profiles
            WHERE profile_slug = %s
              AND is_public = 1
            LIMIT 1
        """

        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()

        cursor.close()
        conn.close()

        if not profile:
            return jsonify({
                "error": "Profile not found"
            }), 404

        return jsonify(profile), 200

    except Error as e:
        return jsonify({
            "error": "Database error",
            "details": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
