from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

DATABASE = 'stocks.db'


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/buy_stock', methods=['POST'])
def buy_stock():
    # Extract form data
    stock_name = request.form.get('stock_name')
    quantity = request.form.get('quantity')
    username = request.form.get('username')

    # Basic validation
    if not stock_name or not quantity or not username:
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        quantity = int(quantity)
        if quantity <= 0:
            return jsonify({'error': 'Quantity must be a positive integer'}), 400
    except ValueError:
        return jsonify({'error': 'Quantity must be a valid integer'}), 400

    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Parameterized query prevents SQL injection
        cursor.execute(
            '''
            INSERT INTO purchases (username, stock_name, quantity, purchase_time)
            VALUES (?, ?, ?, datetime('now'))
            ''',
            (username, stock_name, quantity)
        )

        conn.commit()
        purchase_id = cursor.lastrowid

        return jsonify({
            'message': 'Purchase recorded successfully',
            'purchase_id': purchase_id,
            'username': username,
            'stock_name': stock_name,
            'quantity': quantity
        }), 201

    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500

    finally:
        if conn:
            conn.close()