from flask import Flask, request, jsonify
import pymysql

app = Flask(__name__)

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="db_user",
        password="db_password",
        database="my_database",
        cursorclass=pymysql.cursors.DictCursor,
    )

@app.route("/change_display_name", methods=["POST"])
def change_display_name():
    new_name = request.form.get("new_name")
    user_id = request.form.get("user_id")

    if not new_name or not user_id:
        return jsonify({"error": "Missing new_name or user_id"}), 400

    try:
        user_id = int(user_id)
    except ValueError:
        return jsonify({"error": "Invalid user_id"}), 400

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            sql = """
                UPDATE users
                SET display_name = %s
                WHERE id = %s
            """
            cursor.execute(sql, (new_name, user_id))
        connection.commit()

        return jsonify({"message": "Display name updated successfully"}), 200

    except pymysql.MySQLError as e:
        connection.rollback()
        return jsonify({"error": str(e)}), 500

    finally:
        connection.close()

if __name__ == "__main__":
    app.run(debug=True)
