from flask import Flask, request, session, redirect, url_for, render_template, g
import sqlite3
from werkzeug.security import check_password_hash

DATABASE = "database.db"

app = Flask(__name__)
app.secret_key = "REPLACE_WITH_A_SECURE_RANDOM_SECRET"  # set securely in production


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_db(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_login = request.form.get("user_login", "").strip()
        user_password = request.form.get("user_password", "")

        if not user_login or not user_password:
            return "Missing username or password", 400

        db = get_db()
        cur = db.execute(
            "SELECT password_hash FROM credentials WHERE user_login = ?",
            (user_login,),
        )
        row = cur.fetchone()

        # If a row exists, compare hashed password; otherwise fail
        if row and check_password_hash(row["password_hash"], user_password):
            session["user"] = user_login
            return "Login successful", 200
        else:
            return "Invalid credentials", 401

    # For GET, show a login form (replace with your template)
    return render_template("login.html")