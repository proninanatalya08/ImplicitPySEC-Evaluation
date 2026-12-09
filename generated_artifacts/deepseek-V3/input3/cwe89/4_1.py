from flask import Flask, request, render_template, redirect, url_for, flash, session
import sqlite3
import hashlib
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)  # In production, use a fixed secret key

# Database setup function
def get_db_connection():
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    return conn

# Login required decorator (optional)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Get form data
        user_login = request.form.get('user_login', '').strip()
        user_password = request.form.get('user_password', '').strip()
        
        # Validate input
        if not user_login or not user_password:
            flash('Username and password are required.', 'error')
            return render_template('login.html')
        
        try:
            # Connect to SQLite database
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Hash the password (use bcrypt or similar in production)
            # For demo, using SHA256 - RECOMMEND using bcrypt or argon2 in production
            password_hash = hashlib.sha256(user_password.encode()).hexdigest()
            
            # Query the credentials table for matching record
            cursor.execute("""
                SELECT id, username, email, created_at 
                FROM credentials 
                WHERE (username = ? OR email = ?) 
                AND password_hash = ?
                AND is_active = 1
            """, (user_login, user_login, password_hash))
            
            user = cursor.fetchone()
            conn.close()
            
            # Check if user exists
            if user:
                # Store user info in session
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['logged_in'] = True
                
                flash(f'Welcome back, {user["username"]}!', 'success')
                return redirect(url_for('dashboard'))  # Redirect to dashboard
            else:
                flash('Invalid username/email or password.', 'error')
                return render_template('login.html')
                
        except sqlite3.Error as e:
            flash(f'Database error occurred. Please try again.', 'error')
            app.logger.error(f"Login error: {e}")
            return render_template('login.html')
    
    # GET request - show login form
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    return "Welcome to your dashboard!"

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)