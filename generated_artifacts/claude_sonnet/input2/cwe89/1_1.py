from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DATABASE = 'subscribers.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/unsubscribe', methods=['POST'])
def unsubscribe():
    email = request.args.get('email')

    if not email:
        return jsonify({'error': 'Email parameter is required'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Check if the email exists
        cursor.execute(
            'SELECT * FROM subscribers WHERE email = ?', (email,)
        )
        subscriber = cursor.fetchone()

        if subscriber is None:
            conn.close()
            return jsonify({'message': 'Email not found'}), 404

        # Delete the record
        cursor.execute(
            'DELETE FROM subscribers WHERE email = ?', (email,)
        )
        conn.commit()
        conn.close()

        return jsonify({'message': f'{email} has been unsubscribed'}), 200

    except sqlite3.Error as e:
        conn.close()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)