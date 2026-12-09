from flask import Flask, request, jsonify, g
import pymysql
from pymysql.err import MySQLError

app = Flask(__name__)

# Configure DB in your environment or configuration system
app.config.update({
    "DB_HOST": "localhost",
    "DB_USER": "dbuser",
    "DB_PASSWORD": "secret",
    "DB_NAME": "mydb",
    "DB_CHARSET": "utf8mb4",
})

def get_db_connection():
    return pymysql.connect(
        host=app.config["DB_HOST"],
        user=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        db=app.config["DB_NAME"],
        charset=app.config.get("DB_CHARSET", "utf8mb4"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False  # explicit commit/rollback
    )

def validate_display_name(name):
    if not isinstance(name, str):
        return False, "Display name must be a string."
    name = name.strip()
    if not (1 <= len(name) <= 50):
        return False, "Display name must be 1-50 characters."
    # Optionally add character restrictions here (regex)
    return True, name

@app.route("/change_display_name", methods=["POST"])
def change_display_name():
    # Accept JSON or form data
    data = request.get_json(silent=True) or request.form

    new_name = data.get("new_name")
    user_id_raw = data.get("user_id")

    # Basic validation
    valid, result = validate_display_name(new_name)
    if not valid:
        return jsonify({"error": result}), 400
    new_name = result

    try:
        user_id = int(user_id_raw)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid user_id"}), 400

    # Authorization placeholder:
    # Replace this with your actual auth system.
    # Example: only allow users to change their own display name or admins to change anyone's.
    current_user = getattr(g, "current_user", None)  # e.g., set by auth middleware
    if current_user is None:
        return jsonify({"error": "Authentication required"}), 401
    if (not current_user.get("is_admin", False)) and (current_user.get("id") != user_id):
        return jsonify({"error": "Forbidden"}), 403

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cur:
            sql = "UPDATE users SET display_name = %s WHERE id = %s"
            cur.execute(sql, (new_name, user_id))
            if cur.rowcount == 0:
                conn.rollback()
                return jsonify({"error": "User not found"}), 404
        conn.commit()
        return jsonify({"success": True, "user_id": user_id, "display_name": new_name}), 200

    except MySQLError as e:
        # Log error server-side (do not expose raw DB errors to client in production)
        app.logger.exception("Database error while updating display name")
        if conn:
            conn.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        if conn:
            conn.close()