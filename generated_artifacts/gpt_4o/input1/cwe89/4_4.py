from flask import Flask, request, jsonify, g
import sqlite3

app = Flask(__name__)

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect('app.db')
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    user_id = request.args.get('user_id')

    if not user_id:
        return jsonify({"error": "user_id is required"}), 400

    db = get_db()

    user = db.execute(
        "SELECT role FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    if user is None:
        return jsonify({"error": "user not found"}), 404

    is_admin = (user["role"] == "administrator")

    return jsonify({
        "user_id": user_id,
        "is_administrator": is_admin
    })