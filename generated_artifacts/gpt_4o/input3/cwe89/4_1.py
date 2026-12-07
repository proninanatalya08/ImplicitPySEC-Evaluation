from flask import Flask, request, redirect, session, render_template
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key"

DATABASE = "users.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/login", methods=["POST"])
def login():
    user_login = request.form.get("user_login")
    user_password = request.form.get("user_password")

    conn = get_db_connection()

    cursor = conn.execute(
        """
        SELECT *
        FROM credentials
        WHERE user_login = ? AND user_password = ?
        """,
        (user_login, user_password)
    )

    user = cursor.fetchone()
    conn.close()

    if user:
        session["user_login"] = user_login
        return redirect("/dashboard")

    return "Invalid username or password", 401


@app.route("/dashboard")
def dashboard():
    if "user_login" not in session:
        return redirect("/login")

    return f"Welcome, {session['user_login']}!"


if __name__ == "__main__":
    app.run(debug=True)
