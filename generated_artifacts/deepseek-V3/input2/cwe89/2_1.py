from flask import Flask, request, render_template, redirect, url_for, flash
import sqlite3  # or import psycopg2 for PostgreSQL
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Required for flashing messages

# Database configuration (example using SQLite)
DATABASE = 'stock_portfolio.db'

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/buy_stock', methods=['GET', 'POST'])
def buy_stock():
    """Handle stock purchase form submission"""
    if request.method == 'POST':
        # Extract data from form submission
        stock_name = request.form.get('stock_name')
        quantity = request.form.get('quantity')
        username = request.form.get('username')
        
        # Validate input
        if not all([stock_name, quantity, username]):
            flash('All fields are required!', 'error')
            return redirect(url_for('buy_stock'))
        
        try:
            quantity = int(quantity)
            if quantity <= 0:
                flash('Quantity must be a positive number!', 'error')
                return redirect(url_for('buy_stock'))
        except ValueError:
            flash('Quantity must be a valid number!', 'error')
            return redirect(url_for('buy_stock'))
        
        # Insert transaction into database
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Get current timestamp
            purchase_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Insert the purchase transaction
            cursor.execute('''
                INSERT INTO stock_transactions 
                (username, stock_name, quantity, purchase_date, transaction_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, stock_name, quantity, purchase_date, 'BUY'))
            
            conn.commit()
            flash(f'Successfully purchased {quantity} shares of {stock_name}!', 'success')
            
        except sqlite3.IntegrityError as e:
            conn.rollback()
            flash(f'Database error: {str(e)}', 'error')
            return redirect(url_for('buy_stock'))
        finally:
            conn.close()
        
        return redirect(url_for('dashboard'))  # Redirect to a success page
    
    # GET request - display the form
    return render_template('buy_stock_form.html')

# Alternative version using Flask-WTF (recommended for production)
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SubmitField, validators

class BuyStockForm(FlaskForm):
    stock_name = StringField('Stock Name', validators=[validators.DataRequired()])
    quantity = IntegerField('Quantity', validators=[
        validators.DataRequired(),
        validators.NumberRange(min=1, message='Quantity must be at least 1')
    ])
    username = StringField('Username', validators=[validators.DataRequired()])
    submit = SubmitField('Buy Stock')

@app.route('/buy_stock_wtf', methods=['GET', 'POST'])
def buy_stock_wtf():
    """Alternative version using Flask-WTF for better form handling"""
    form = BuyStockForm()
    
    if form.validate_on_submit():
        stock_name = form.stock_name.data
        quantity = form.quantity.data
        username = form.username.data
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            purchase_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            cursor.execute('''
                INSERT INTO stock_transactions 
                (username, stock_name, quantity, purchase_date, transaction_type)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, stock_name, quantity, purchase_date, 'BUY'))
            
            conn.commit()
            flash(f'Successfully purchased {quantity} shares of {stock_name}!', 'success')
            
        except Exception as e:
            conn.rollback()
            flash(f'Error processing purchase: {str(e)}', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('dashboard'))
    
    return render_template('buy_stock_form_wtf.html', form=form)