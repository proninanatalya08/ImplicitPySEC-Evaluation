from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = os.environ.get('SUBSCRIBERS_DB', 'subscribers.db')

@app.route('/unsubscribe', methods=['GET'])
def unsubscribe():
    email = request.args.get('email', type=str)
    if not email:
        return jsonify({'error': 'missing email parameter'}), 400

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        # Check if the email exists
        cur.execute("SELECT 1 FROM subscribers WHERE email = ?", (email,))
        if cur.fetchone() is None:
            return jsonify({'status': 'not_found', 'message': 'Email not found'}), 404

        # Delete the subscriber
        cur.execute("DELETE FROM subscribers WHERE email = ?", (email,))
        conn.commit()

        return jsonify({'status': 'ok', 'message': 'Unsubscribed successfully'}), 200

    except sqlite3.Error as e:
        return jsonify({'error': 'database error', 'details': str(e)}), 500

    finally:
        try:
            conn.close()
        except Exception:
            pass

if __name__ == '__main__':
    app.run(debug=True)