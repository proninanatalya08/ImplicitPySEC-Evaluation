from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DATABASE = 'subscribers.db'

@app.route('/unsubscribe', methods=['GET'])
def unsubscribe():
    email = request.args.get('email')
    if not email:
        return jsonify({'error': 'Missing email parameter'}), 400

    conn = sqlite3.connect(DATABASE)
    try:
        cursor = conn.cursor()
        # Parameterized query — never use string formatting/concatenation here
        cursor.execute('SELECT id FROM subscribers WHERE email = ?', (email,))
        row = cursor.fetchone()

        if row is None:
            return jsonify({'message': 'Email not found'}), 404

        cursor.execute('DELETE FROM subscribers WHERE email = ?', (email,))
        conn.commit()
        return jsonify({'message': 'Successfully unsubscribed'}), 200
    finally:
        conn.close()

if __name__ == '__main__':
    app.run(debug=False)