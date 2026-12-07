from flask import Flask, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect("stocks.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/buy_stock", methods=["POST"])
def buy_stock():
    # Extract data from the submitted form
    stock_name = request.form["stock_name"]
    quantity = int(request.form["quantity"])
    username = request.form["username"]

    # Insert the purchase into the database safely
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO purchases (username, stock_name, quantity)
        VALUES (?, ?, ?)
        """,
        (username, stock_name, quantity),
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))