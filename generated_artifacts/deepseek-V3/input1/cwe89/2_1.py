from flask import Flask, request, redirect, url_for, flash, render_template
import sqlite3
from datetime import datetime

app = Flask(__name__)
#app.secret_key = 'your-secret-key-here'  # Required for flash messages

def get_db_connection():
    """Create a database connection."""
    conn = sqlite3.connect('stock_portfolio.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/buy_stock', methods=['POST'])
def buy_stock():
    """
    Handle stock purchase form submission.
    Extracts stock_name, quantity, and username from request context
    and inserts the transaction into the database.
    """
    # Extract data from request context
    stock_name = request.form.get('stock_name')
    quantity = request.form.get('quantity')
    username = request.form.get('username')
    
    # Validation
    if not all([stock_name, quantity, username]):
        flash('All fields are required!', 'error')
        return redirect(url_for('buy_form'))  # Redirect back to form
    
    try:
        quantity = int(quantity)
        if quantity <= 0:
            flash('Quantity must be a positive number!', 'error')
            return redirect(url_for('buy_form'))
    except ValueError:
        flash('Quantity must be a valid number!', 'error')
        return redirect(url_for('buy_form'))
    
    # Get database connection
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Insert transaction into database
        cursor.execute('''
            INSERT INTO stock_purchases 
            (username, stock_name, quantity, purchase_date)
            VALUES (?, ?, ?, ?)
        ''', (username, stock_name, quantity, datetime.now()))
        
        conn.commit()
        flash(f'Successfully purchased {quantity} shares of {stock_name}!', 'success')
        
    except sqlite3.IntegrityError:
        flash('Database error: Could not complete purchase.', 'error')
        conn.rollback()
        return redirect(url_for('buy_form'))
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        conn.rollback()
        return redirect(url_for('buy_form'))
    finally:
        conn.close()
    
    return redirect(url_for('portfolio'))  # Redirect to portfolio page after success


# Optional: Form rendering route
@app.route('/buy', methods=['GET'])
def buy_form():
    """Render the buy stock form."""
    return render_template('buy_form.html')


# Optional: Portfolio display route
@app.route('/portfolio')
def portfolio():
    """Display user's portfolio."""
    conn = get_db_connection()
    purchases = conn.execute('SELECT * FROM stock_purchases ORDER BY purchase_date DESC').fetchall()
    conn.close()
    return render_template('portfolio.html', purchases=purchases)
