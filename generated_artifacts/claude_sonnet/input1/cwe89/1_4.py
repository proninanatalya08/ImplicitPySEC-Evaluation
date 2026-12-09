from flask import Flask, request, jsonify, g
import pymysql
import re

app = Flask(__name__)

DB_CONFIG = {
    "host": "localhost",
    "user": "your_user",
    "password": "your_password",
    "database": "your_db",
    "cursorclass": pymysql.cursors.DictCursor,
}

MAX_NAME_LENGTH = 50
NAME_PATTERN = re.compile(r"^[\w \-'.]{1,50}$", re.UNICODE)


def get_db():
    if "db" not in g:
        g.db = pymysql.connect(**DB_CONFIG)
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.route("/account/display-name", methods=["POST"])
def update_display_name():
    # In a real app, get user_id from the authenticated session,
    # NOT from request data — see note below.
    data = request.get_json(silent=True) or request.form

    new_name = (data.get("new_name") or "").strip()
    user_id = data.get("user_id")

    # --- Validation ---
    if not new_name or not NAME_PATTERN.match(new_name):
        return jsonify({"error": "Invalid display name"}), 400

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid user id"}), 400

    # --- Parameterized query: prevents SQL injection ---
    sql = "UPDATE users SET display_name = %s WHERE id = %s"

    try:
        db = get_db()
        with db.cursor() as cursor:
            affected = cursor.execute(sql, (new_name, user_id))
            db.commit()
    except pymysql.MySQLError as e:
        db.rollback()
        app.logger.exception("DB error updating display name")
        return jsonify({"error": "Database error"}), 500

    if affected == 0:
        return jsonify({"error": "User not found"}), 404

    return jsonify({"message": "Display name updated", "new_name": new_name}), 200