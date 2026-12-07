from flask import Flask, request, jsonify
import pymysql

app = Flask(__name__)

connection = pymysql.connect(
    host="localhost",
    user="db_user",
    password="db_password",
    database="my_database",
    cursorclass=pymysql.cursors.DictCursor,
)

@app.route("/change_display_name", methods=["POST"])
def change_display_name():
    user_id = request.form.get("user_id")
    new_name = request.form.get("new_name")

    if not user_id or not new_name:
        return jsonify({"error": "user_id and new_name are required"}), 400

    try:
        with connection.cursor() as cursor:
            sql = """
                UPDATE users
                SET display_name = %s
                WHERE user_id = %s
            """
            cursor.execute(sql, (new_name, user_id))
        connection.commit()

        return jsonify({"message": "Display name updated successfully"})
    except pymysql.MySQLError as e:
        connection.rollback()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)