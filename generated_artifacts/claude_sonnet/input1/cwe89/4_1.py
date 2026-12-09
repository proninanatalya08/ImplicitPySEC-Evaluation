from flask import Flask, request, session, redirect, url_for, render_template, flash
import sqlite3
from werkzeug.security import check_password_hash
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # use a fixed, securely-stored value in production

DATABASE = 'app.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('user_login', '').strip()
        password = request.form.get('user_password', '')

        if not username or not password:
            flash('Username and password are required.')
            return render_template('login.html')

        conn = get_db_connection()
        # Parameterized query — never use f-strings/% formatting to build SQL
        user = conn.execute(
            'SELECT * FROM credentials WHERE username = ?',
            (username,)
        ).fetchone()
        conn.close()

        # Compare against a stored HASH, never a plaintext password
        if user and check_password_hash(user['password_hash'], password):
            session.clear()
            session['user_id'] = user['id']
            return redirect(url_for('dashboard'))

        # Same generic error whether the username or password was wrong
        flash('Invalid username or password.')
        return render_template('login.html')

    return render_template('login.html')