from flask import Flask, request, render_template, redirect, url_for, flash
import sqlite3  # or import psycopg2 for PostgreSQL
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flashing messages

def get_db_connection():
    """Establish database connection"""
    # For SQLite
    conn = sqlite3.connect('stock_portfolio.db')
    conn.row_factory = sqlite3.Row
    return conn
    
    # For PostgreSQL/MySQL, use:
    # import psycopg2
    # return psycopg2.connect(
    #     host='localhost',
    #     database='stock_db',
    #     user='your_user',
    #     password='your_password'
    # )

@app.route('/buy', methods=['GET', 'POST'])
def buy_stock():
    """
    View function that handles stock purchase form submission.
    GET: Display the purchase form
    POST: Process the purchase transaction
    """
    if request.method == 'GET':
        # Render the form template
        return render_template('buy_stock.html')
    
    # Handle POST request - form submission
    try:
        # Extract data from request context
        stock_name = request.form.get('stock_name')
        quantity = request.form.get('quantity')
        username = request.form.get('username')
        
        # Validate required fields
        if not all([stock_name, quantity, username]):
            flash('All fields are required', 'error')
            return redirect(url_for('buy_stock'))
        
        # Validate quantity is a positive integer
        try:
            quantity = int(quantity)
            if quantity <= 0:
                flash('Quantity must be a positive number', 'error')
                return redirect(url_for('buy_stock'))
        except ValueError:
            flash('Quantity must be a valid number', 'error')
            return redirect(url_for('buy_stock'))
        
        # Insert transaction into database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Using parameterized query to prevent SQL injection
        cursor.execute('''
            INSERT INTO stock_purchases 
            (stock_name, quantity, username, purchase_date) 
            VALUES (?, ?, ?, ?)
        ''', (stock_name, quantity, username, datetime.now()))
        
        # Alternative for PostgreSQL with named parameters:
        # cursor.execute('''
        #     INSERT INTO stock_purchases 
        #     (stock_name, quantity, username, purchase_date) 
        #     VALUES (%(stock_name)s, %(quantity)s, %(username)s, %(purchase_date)s)
        # ''', {
        #     'stock_name': stock_name,
        #     'quantity': quantity,
        #     'username': username,
        #     'purchase_date': datetime.now()
        # })
        
        conn.commit()
        conn.close()
        
        flash(f'Successfully purchased {quantity} shares of {stock_name}!', 'success')
        return redirect(url_for('portfolio'))  # Redirect to portfolio page
        
    except sqlite3.Error as e:
        flash(f'Database error: {str(e)}', 'error')
        return redirect(url_for('buy_stock'))
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('buy_stock'))