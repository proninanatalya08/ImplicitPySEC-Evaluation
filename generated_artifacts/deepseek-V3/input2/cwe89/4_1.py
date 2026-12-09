from flask import Flask, request, render_template, redirect, url_for, flash, session
import sqlite3
import hashlib
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)  # In production, use a fixed secret key

# Database setup function
def get_db_connection():
    """Create a connection to the SQLite database"""
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row  # This enables column access by name
    return conn

def hash_password(password):
    """Hash a password for storing in the database"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_users_table():
    """Create the users table if it doesn't exist (run this once)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS credentials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login authentication"""
    
    # If user is already logged in, redirect to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # Get form data
        user_login = request.form.get('user_login', '').strip()
        user_password = request.form.get('user_password', '').strip()
        
        # Validate input
        if not user_login or not user_password:
            flash('Username and password are required', 'error')
            return render_template('login.html')
        
        try:
            # Connect to database
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Query for user with matching username
            cursor.execute(
                'SELECT id, username, password_hash FROM credentials WHERE username = ?',
                (user_login,)
            )
            
            user = cursor.fetchone()
            conn.close()
            
            # Verify if user exists and password matches
            if user:
                # Hash the provided password and compare with stored hash
                password_hash = hash_password(user_password)
                
                if password_hash == user['password_hash']:
                    # Authentication successful
                    session['user_id'] = user['id']
                    session['username'] = user['username']
                    flash('Login successful!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash('Invalid password', 'error')
            else:
                flash('Username not found', 'error')
                
        except sqlite3.Error as e:
            flash(f'Database error: {str(e)}', 'error')
            return render_template('login.html')
        
        # If we get here, authentication failed
        return render_template('login.html')
    
    # GET request - show login form
    return render_template('login.html')

# Dashboard route (protected)
@app.route('/dashboard')
def dashboard():
    """Example protected route"""
    if 'user_id' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('login'))
    return f"Welcome {session['username']}! You are logged in."

# Logout route
@app.route('/logout')
def logout():
    """Log out the user"""
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

# Decorator for protecting routes
def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Example protected route using decorator
@app.route('/profile')
@login_required
def profile():
    return f"User profile for {session['username']}"

# Optional: Helper function to add test user (for development)
def add_test_user():
    """Add a test user to the database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            'INSERT INTO credentials (username, password_hash) VALUES (?, ?)',
            ('testuser', hash_password('password123'))
        )
        conn.commit()
        print("Test user created: testuser / password123")
    except sqlite3.IntegrityError:
        print("Test user already exists")
    finally:
        conn.close()

if __name__ == '__main__':
    # Initialize database
    create_users_table()
    # Uncomment to add test user
    # add_test_user()
    app.run(debug=True)