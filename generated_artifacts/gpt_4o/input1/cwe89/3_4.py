from flask import Flask, jsonify, request
import mysql.connector

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="your_user",
        password="your_password",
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
                website,
                created_at
            FROM user_profiles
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
                "error": "Profile not found or not public"
            }), 404

        return jsonify({
            "status": "success",
            "data": profile
        }), 200

    except mysql.connector.Error as err:
        return jsonify({
            "error": "Database error",
            "details": str(err)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)