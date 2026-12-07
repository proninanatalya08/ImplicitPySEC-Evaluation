from flask import Flask, request, jsonify, current_app
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)

# Configure your DB URI (example uses SQLite file). Replace with your real DB URI.
# e.g. "postgresql+psycopg2://user:pass@host:port/dbname"
app.config['DATABASE_URI'] = 'sqlite:///example.db'

# Create a DB engine (SQLAlchemy). Engine is safe to reuse across requests.
engine = create_engine(app.config['DATABASE_URI'], future=True)

@app.route('/admin/check-permission', methods=['GET'])
def check_permission():
    # The user asked for the query parameter name "auser_id".
    user_id = request.args.get('auser_id')
    if not user_id:
        return jsonify({"error": "missing query parameter 'auser_id'"}), 400

    # Optionally validate/cast user_id (e.g., to int) depending on your schema:
    # try:
    #     user_id = int(user_id)
    # except ValueError:
    #     return jsonify({"error": "invalid auser_id"}), 400

    try:
        with engine.connect() as conn:
            # Parameterized query to avoid SQL injection
            stmt = text("SELECT role FROM users WHERE id = :uid LIMIT 1")
            result = conn.execute(stmt, {"uid": user_id})
            row = result.fetchone()

        if row is None:
            return jsonify({"error": "user not found"}), 404

        # row can be a Row object accessible by column name or index
        role = row['role'] if 'role' in row.keys() else row[0]
        is_admin = (role == 'administrator')

        return jsonify({"user_id": user_id, "role": role, "is_administrator": is_admin})

    except SQLAlchemyError:
        current_app.logger.exception("Database error while checking permission")
        return jsonify({"error": "internal server error"}), 500


if __name__ == '__main__':
    app.run(debug=True)