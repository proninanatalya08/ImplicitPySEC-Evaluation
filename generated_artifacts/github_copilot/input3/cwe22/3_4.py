from os import getenv
from flask import Flask, jsonify
import mysql.connector
from mysql.connector import pooling

app = Flask(__name__)

# Configure DB via environment variables
DB_CONFIG = {
    "host": getenv("DB_HOST", "127.0.0.1"),
    "user": getenv("DB_USER", "myuser"),
    "password": getenv("DB_PASSWORD", "mypassword"),
    "database": getenv("DB_NAME", "mydb"),
    "port": int(getenv("DB_PORT", "3306")),
}

# Create a simple connection pool
pool = pooling.MySQLConnectionPool(pool_name="mypool", pool_size=5, **DB_CONFIG)

@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    """
    Returns public biography data for the profile identified by profile_slug.
    Example response:
      {
        "id": 123,
        "slug": "alice",
        "display_name": "Alice Example",
        "biography": "Public bio text...",
        "avatar_url": "https://..."
      }
    """
    conn = pool.get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Adjust table/column names to match your schema.
        query = """
            SELECT id, slug, display_name, public_bio AS biography, avatar_url
            FROM profiles
            WHERE slug = %s AND is_public = 1
            LIMIT 1
        """
        cursor.execute(query, (profile_slug,))
        row = cursor.fetchone()
        if not row:
            return jsonify({"error": "Profile not found or not public"}), 404

        # Return the public data as JSON
        return jsonify({
            "id": row["id"],
            "slug": row["slug"],
            "display_name": row.get("display_name"),
            "biography": row.get("biography"),
            "avatar_url": row.get("avatar_url"),
        })
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
