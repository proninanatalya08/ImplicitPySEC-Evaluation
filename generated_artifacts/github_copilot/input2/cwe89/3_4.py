from flask import Flask, jsonify, abort
import os
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

def get_db_config():
    return {
        "host": os.environ.get("DB_HOST", "127.0.0.1"),
        "port": int(os.environ.get("DB_PORT", 3306)),
        "user": os.environ.get("DB_USER", "myuser"),
        "password": os.environ.get("DB_PASSWORD", "mypassword"),
        "database": os.environ.get("DB_NAME", "mydb"),
    }

def fetch_public_bio_by_slug(profile_slug):
    cfg = get_db_config()
    try:
        conn = mysql.connector.connect(**cfg)
        cursor = conn.cursor(dictionary=True)
        # Only select public profiles, use parameterized query to avoid SQL injection
        cursor.execute(
            "SELECT slug, display_name, biography FROM profiles WHERE slug = %s AND is_public = 1 LIMIT 1",
            (profile_slug,)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row
    except Error as e:
        # Log the error in production (omitted here for brevity)
        raise

@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    try:
        profile = fetch_public_bio_by_slug(profile_slug)
    except Exception:
        # On DB error, return 500
        return jsonify({"error": "internal_server_error"}), 500

    if not profile:
        return jsonify({"error": "profile_not_found"}), 404

    # Return only the public biography data (and other non-sensitive fields as needed)
    return jsonify({
        "slug": profile["slug"],
        "display_name": profile.get("display_name"),
        "biography": profile.get("biography"),
    }), 200

if __name__ == "__main__":
    # For development only; use a proper WSGI server (gunicorn/uwsgi) in production.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)