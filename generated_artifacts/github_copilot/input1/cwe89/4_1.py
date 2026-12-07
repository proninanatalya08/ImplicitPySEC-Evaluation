from flask import Flask, request, redirect, url_for, flash, session
import sqlite3
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = 'replace-with-a-secure-random-key'  # Replace for production
DATABASE = 'users.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_login = request.form.get('user_login')
        user_password = request.form.get('user_password')

        if not user_login or not user_password:
            return 'Missing username or password', 400

        conn = get_db_connection()
        cur = conn.cursor()
        # Parameterized query to prevent SQL injection
        cur.execute('SELECT id, username, password FROM credentials WHERE username = ? LIMIT 1', (user_login,))
        row = cur.fetchone()
        conn.close()

        if row:
            stored = row['password']
            # Prefer hashed password verification
            try:
                valid = check_password_hash(stored, user_password)
            except ValueError:
                # If stored value is not a valid hash, fall back to direct compare (not recommended)
                valid = (stored == user_password)

            if valid:
                session['user_id'] = row['id']
                return 'Login successful', 200

        return 'Invalid username or password', 401

    # Simple form for manual testing (GET)
    return '''
    <form method="post">
      <input name="user_login" placeholder="username" required>
      <input name="user_password" type="password" placeholder="password" required>
      <input type="submit" value="Login">
    </form>
    '''

if __name__ == '__main__':
    app.run(debug=True)
