from flask import Flask, request, jsonify, session
import pymysql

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

    # --- Basic input validation ---
    if not new_name or not user_id:
        return jsonify({'error': 'new_name and user_id are required'}), 400

    new_name = new_name.strip()
    if not (1 <= len(new_name) <= 50):
        return jsonify({'error': 'Display name must be 1-50 characters'}), 400

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({'error': 'user_id must be an integer'}), 400

    # --- Authorization check ---
    # Never trust user_id from the request body alone — verify the
    # logged-in user is only editing their own account (or is an admin).
    if 'user_id' not in session or session['user_id'] != user_id:
        return jsonify({'error': 'Unauthorized'}), 403

    conn = None
    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            # Parameterized query — pymysql handles escaping,
            # preventing SQL injection.
            sql = "UPDATE users SET display_name = %s WHERE id = %s"
            cursor.execute(sql, (new_name, user_id))

            if cursor.rowcount == 0:
                conn.rollback()
                return jsonify({'error': 'User not found'}), 404

        conn.commit()
        return jsonify({'message': 'Display name updated successfully'}), 200

    except pymysql.MySQLError as e:
        if conn:
            conn.rollback()
        app.logger.error(f"Database error updating display name: {e}")
        return jsonify({'error': 'Internal server error'}), 500

    finally:
        if conn:
            conn.close()