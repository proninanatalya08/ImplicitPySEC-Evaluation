from flask import request, redirect, url_for, flash
import sqlite3  # or your DB driver (psycopg2, pymysql, etc.)

def get_db_connection():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/buy_stock", methods=["POST"])
def buy_stock():
    # Extract form data
    stock_name = request.form.get("stock_name")
    quantity = request.form.get("quantity")
    username = request.form.get("username")

    # Basic validation
    if not stock_name or not quantity or not username:
        flash("Missing required fields.")
        return redirect(url_for("dashboard"))

    try:
        quantity = int(quantity)
    except ValueError:
        flash("Quantity must be a number.")
        return redirect(url_for("dashboard"))

    # Insert into database
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO stock_transactions (username, stock_name, quantity)
        VALUES (?, ?, ?)
        """,
        (username, stock_name, quantity)
    )

    conn.commit()
    conn.close()

    flash("Stock purchase recorded successfully!")
    return redirect(url_for("dashboard"))