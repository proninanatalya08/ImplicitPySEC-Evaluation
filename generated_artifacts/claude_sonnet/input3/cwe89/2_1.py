from flask import Flask, request, jsonify, flash, redirect, url_for
import sqlite3  # swap for your actual DB driver (psycopg2, mysql-connector, etc.)

app = Flask(__name__)
DATABASE = 'trading.db'


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/buy_stock', methods=['POST'])
def buy_stock():
    # 1. Extract form data
    stock_name = request.form.get('stock_name', '').strip()
    quantity_raw = request.form.get('quantity', '').strip()
    username = request.form.get('username', '').strip()

    # 2. Validate input
    if not stock_name or not username:
        return jsonify({'error': 'stock_name and username are required'}), 400

    if not quantity_raw.isdigit() or int(quantity_raw) <= 0:
        return jsonify({'error': 'quantity must be a positive integer'}), 400

    quantity = int(quantity_raw)

    # 3. Insert into the database using a parameterized query
    #    (never use string formatting/concatenation with SQL — that's how
    #    SQL injection vulnerabilities happen)
    conn = get_db_connection()
    try:
        conn.execute(
            '''
            INSERT INTO transactions (username, stock_name, quantity, transaction_type)
            VALUES (?, ?, ?, ?)
            ''',
            (username, stock_name, quantity, 'BUY')
        )
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        return jsonify({'error': 'Database error', 'details': str(e)}), 500
    finally:
        conn.close()

    return jsonify({
        'message': f'Purchase recorded: {quantity} shares of {stock_name} for {username}'
    }), 201