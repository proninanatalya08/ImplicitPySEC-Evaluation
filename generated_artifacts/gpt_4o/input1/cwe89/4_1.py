from flask import Flask, request, redirect, url_for, render_template, session, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "your_secret_key_here"


def get_db_connection():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_login = request.form.get("user_login")
        user_password = request.form.get("user_password")

        if not user_login or not user_password:
            flash("Please fill in all fields.")
            return redirect(url_for("login"))

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT * FROM credentials
            WHERE username = ? AND password = ?
            """,
            (user_login, user_password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = user_login
            flash("Login successful!")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return f"Welcome, {session['user']}!"


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)