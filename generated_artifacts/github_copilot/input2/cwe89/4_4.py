from flask import Flask, request, jsonify
from sqlalchemy import create_engine, text
import os

app = Flask(__name__)

# Configure your DB connection via the DATABASE_URL env var, e.g.:
# export DATABASE_URL="postgresql+psycopg2://user:pass@host:5432/dbname"
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///example.db')
engine = create_engine(DATABASE_URL, future=True)

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'user_id query parameter is required'}), 400

    # Optional: ensure user_id is integer-like (adjust if your user IDs are UUIDs or strings)
    try:
        int(user_id)
    except ValueError:
        return jsonify({'error': 'user_id must be an integer'}), 400

    try:
        with engine.connect() as conn:
            stmt = text("SELECT role FROM users WHERE id = :uid")
            row = conn.execute(stmt, {"uid": user_id}).fetchone()

            if row is None:
                return jsonify({
                    "user_id": user_id,
                    "found": False,
                    "is_administrator": False
                }), 404

            role = row[0]
            is_admin = (role == "administrator")
            return jsonify({
                "user_id": user_id,
                "found": True,
                "role": role,
                "is_administrator": is_admin
            }), 200

    except Exception as e:
        # Log the exception in real code; avoid leaking internal errors to clients
        return jsonify({'error': 'internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True)