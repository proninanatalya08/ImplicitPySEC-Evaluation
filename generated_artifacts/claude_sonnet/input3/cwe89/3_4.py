from flask import Flask, jsonify, abort
import mysql.connector
from mysql.connector import pooling
import re

app = Flask(__name__)

# Connection pool (adjust credentials/config as needed)
db_pool = pooling.MySQLConnectionPool(
    pool_name="profile_pool",
    pool_size=5,
    host="localhost",
    user="your_user",
    password="your_password",
    database="your_db"
)

SLUG_PATTERN = re.compile(r'^[a-zA-Z0-9\-_]+$')

@app.route('/view-profile/<profile_slug>', methods=['GET'])
def view_profile(profile_slug):
    # Basic input validation — reject anything that isn't a plausible slug
    if not SLUG_PATTERN.match(profile_slug):
        abort(400, description="Invalid profile slug format")

    conn = None
    try:
        conn = db_pool.get_connection()
        cursor = conn.cursor(dictionary=True)

        # Parameterized query — never string-format user input into SQL
        query = """
            SELECT slug, display_name, biography, avatar_url, joined_at
            FROM profiles
            WHERE slug = %s AND is_public = 1
            LIMIT 1
        """
        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()
        cursor.close()

        if profile is None:
            abort(404, description="Profile not found")

        # Convert datetime fields to string for JSON serialization
        if profile.get('joined_at') is not None:
            profile['joined_at'] = profile['joined_at'].isoformat()

        return jsonify(profile), 200

    except mysql.connector.Error as err:
        app.logger.error(f"Database error: {err}")
        abort(500, description="Internal server error")
    finally:
        if conn is not None:
            conn.close()

if __name__ == '__main__':
    app.run(debug=False)