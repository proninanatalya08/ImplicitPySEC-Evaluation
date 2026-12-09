from flask import Flask, jsonify, abort
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# Centralize DB connection config (better: load from env vars)
DB_CONFIG = {
    "host": "localhost",
    "user": "app_user",
    "password": "your_password",
    "database": "your_database",
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Parameterized query — prevents SQL injection
        query = """
            SELECT slug, display_name, biography, avatar_url, created_at
            FROM profiles
            WHERE slug = %s AND is_public = TRUE
            LIMIT 1
        """
        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()

        if profile is None:
            abort(404, description="Profile not found")

        # Convert datetime fields to ISO strings for JSON serialization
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
    app.run(debug=True)