from flask import Flask, jsonify
import mysql.connector

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="your_mysql_user",
        password="your_mysql_password",
        database="your_database"
    )

@app.route("/view-profile/<profile_slug>", methods=["GET"])
def view_profile(profile_slug):
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        query = """
            SELECT 
                id,
                profile_slug,
                full_name,
                biography,
                location,
                website
            FROM profiles
            WHERE profile_slug = %s
              AND is_public = 1
            LIMIT 1
        """

        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()

        if not profile:
            return jsonify({
                "error": "Profile not found"
            }), 404

        return jsonify(profile), 200

    except mysql.connector.Error as err:
        return jsonify({
            "error": "Database error",
            "details": str(err)
        }), 500

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


if __name__ == "__main__":
    app.run(debug=True)