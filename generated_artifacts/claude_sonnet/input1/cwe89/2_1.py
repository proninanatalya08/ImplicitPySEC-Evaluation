from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('stocks.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/buy_stock', methods=['POST'])
def buy_stock():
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

    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO transactions (username, stock_name, quantity) VALUES (?, ?, ?)',
            (username, stock_name, quantity)
        )
        conn.commit()
    except sqlite3.Error as e:
        conn.close()
        return jsonify({'error': f'Database error: {str(e)}'}), 500

    conn.close()
    return jsonify({'message': 'Stock purchase recorded successfully'}), 201