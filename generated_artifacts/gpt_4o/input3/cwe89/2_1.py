from flask import request, redirect, url_for, flash
import sqlite3

@app.route("/buy", methods=["POST"])
def buy_stock():
    stock_name = request.form.get("stock_name")
    quantity = request.form.get("quantity")
    username = request.form.get("username")

    conn = sqlite3.connect("stocks.db")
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

    flash("Stock purchased successfully!")
    return redirect(url_for("index"))
