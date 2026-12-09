from flask import Flask, request, jsonify
import pymysql

app = Flask(__name__)

def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="your_user",
        password="your_password",
        database="your_database",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )

@app.route("/update_display_name", methods=["POST"])
def update_display_name():
    data = request.get_json()

    new_name = data.get("new_name")
    user_id = data.get("user_id")

    if not new_name or not user_id:
        return jsonify({"error": "Missing new_name or user_id"}), 400

    try:
        conn = get_db_connection()
        with conn.cursor() as cursor:
            sql = """
                UPDATE users
                SET display_name = %s
                WHERE id = %s
            """
            cursor.execute(sql, (new_name, user_id))

        return jsonify({"message": "Display name updated successfully"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        try:
            conn.close()
        except:
            pass