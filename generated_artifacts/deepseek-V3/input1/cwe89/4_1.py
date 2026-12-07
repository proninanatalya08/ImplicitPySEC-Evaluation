from flask import Flask, request, render_template, redirect, url_for, flash, session
import sqlite3
import hashlib
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def hash_password(password):
    """Hash password using SHA-256 (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login authentication route"""
    if request.method == 'POST':
        # Get form data
        user_login = request.form.get('user_login')
        user_password = request.form.get('user_password')
        
        # Validate input
        if not user_login or not user_password:
            flash('Username and password are required')
            return render_template('login.html')
        
        # Hash the password (assuming stored passwords are hashed)
        hashed_password = hash_password(user_password)
        
        # Connect to database and verify credentials
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            # Query to check if credentials match
            # Assuming table structure: credentials (username, password_hash, user_id, etc.)
            cursor.execute(
                "SELECT * FROM credentials WHERE username = ? AND password_hash = ?",
                (user_login, hashed_password)
            )
            
            user = cursor.fetchone()
            
            if user:
                # Successful login - store user info in session
                session['user_id'] = user['id']  # Adjust column name as needed
                session['username'] = user['username']
                session['logged_in'] = True
                
                flash('Login successful!')
                return redirect(url_for('dashboard'))  # Redirect to dashboard
            else:
                # Failed login
                flash('Invalid username or password')
                return render_template('login.html')
                
        except sqlite3.Error as e:
            flash(f'Database error occurred: {str(e)}')
            return render_template('login.html')
        finally:
            conn.close()
    
    # GET request - show login page
    return render_template('login.html')

# Protected route example
@app.route('/dashboard')
def dashboard():
    """Example of a protected route"""
    if not session.get('logged_in'):
        flash('Please login first')
        return redirect(url_for('login'))
    return f"Welcome {session.get('username', 'User')}! You are logged in."

# Logout route
@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out')
    return redirect(url_for('login'))

# Login required decorator (for route protection)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            flash('Please login to access this page')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Optional: Create the database table if it doesn't exist
def init_db():
    """Initialize the database with credentials table"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database when app starts
init_db()

if __name__ == '__main__':
    app.run(debug=True)