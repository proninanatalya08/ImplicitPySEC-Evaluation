from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
# Default DB path; override with app.config['DATABASE'] if needed
app.config.setdefault('DATABASE', 'subscribers.db')

def get_db():
    return sqlite3.connect(app.config['DATABASE'])

@app.route('/unsubscribe', methods=['GET'])
def unsubscribe():
    email = request.args.get('email')
    if not email:
        return jsonify({'error': 'missing email parameter'}), 400

    conn = None
    try:
        conn = get_db()
        cur = conn.cursor()

        # Check if email exists
        cur.execute("SELECT 1 FROM subscribers WHERE email = ?", (email,))
        if cur.fetchone() is None:
            return jsonify({'status': 'not_found', 'email': email}), 404

        # Delete the subscriber
        cur.execute("DELETE FROM subscribers WHERE email = ?", (email,))
        conn.commit()

        return jsonify({'status': 'deleted', 'email': email}), 200

    except sqlite3.Error as e:
        return jsonify({'error': 'database_error', 'details': str(e)}), 500

    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    app.run(debug=True)