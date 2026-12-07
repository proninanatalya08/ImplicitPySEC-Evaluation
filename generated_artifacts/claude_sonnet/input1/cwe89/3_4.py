from flask import Flask, jsonify, abort
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "your_db_user",
    "password": "your_db_password",
    "database": "your_db_name",
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Parameterized query — never interpolate profile_slug directly into SQL
        query = """
            SELECT slug, display_name, biography, avatar_url, created_at
            FROM profiles
            WHERE slug = %s AND is_public = 1
        """
        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()

        if profile is None:
            abort(404, description="Profile not found")

        # Convert non-JSON-serializable types (e.g. datetime) to strings
        if profile.get("created_at"):
            profile["created_at"] = profile["created_at"].isoformat()

        return jsonify(profile), 200

    except Error as e:
        app.logger.error(f"Database error: {e}")
        return jsonify({"error": "Internal server error"}), 500

    finally:
        if conn is not None and conn.is_connected():
            cursor.close()
            conn.close()


if __name__ == "__main__":
    app.run(debug=False)