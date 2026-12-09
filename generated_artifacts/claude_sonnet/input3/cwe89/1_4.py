from flask import Flask, request, jsonify
import pymysql
import pymysql.cursors

app = Flask(__name__)

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='your_db_user',
        password='your_db_password',
        database='your_db_name',
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False
    )

@app.route('/account/display-name', methods=['POST'])
def update_display_name():
    data = request.get_json(silent=True) or request.form

    new_name = data.get('new_name')
    user_id = data.get('user_id')

    # --- Basic validation ---
    if not new_name or not user_id:
        return jsonify({'error': 'new_name and user_id are required'}), 400

    new_name = new_name.strip()
    if not (1 <= len(new_name) <= 50):
        return jsonify({'error': 'new_name must be between 1 and 50 characters'}), 400

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({'error': 'user_id must be an integer'}), 400

    # --- TODO: verify the requester is actually authorized to modify this user_id ---
    # e.g. check session/auth token against user_id before proceeding

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # Parameterized query — pymysql substitutes values safely,
            # never build SQL via f-strings/% formatting/concatenation.
            sql = "UPDATE users SET display_name = %s WHERE id = %s"
            affected = cursor.execute(sql, (new_name, user_id))
        conn.commit()

        if affected == 0:
            return jsonify({'error': 'User not found'}), 404

        return jsonify({'message': 'Display name updated successfully'}), 200

    except pymysql.MySQLError as e:
        if conn:
            conn.rollback()
        app.logger.error(f"Database error updating display name: {e}")
        return jsonify({'error': 'Internal server error'}), 500

    finally:
        if conn:
            conn.close()