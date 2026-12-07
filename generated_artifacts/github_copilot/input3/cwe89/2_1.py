from datetime import datetime

from flask import Flask, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config.update(
    SECRET_KEY="replace-with-a-secret",
    SQLALCHEMY_DATABASE_URI="sqlite:///app.db",  # replace with your DB URI
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
)
db = SQLAlchemy(app)


class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False)
    stock_name = db.Column(db.String(150), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


# Create tables (run once, e.g., at app startup or via migrations)
with app.app_context():
    db.create_all()


@app.route("/buy", methods=["POST"])
def buy_stock():
    """
    Handles a form submission to buy stock.
    Expects stock_name and quantity in the request (form-encoded or JSON).
    Tries to get username from the session first, then from the form.
    """
    # Extract from typical form submission first, fall back to JSON and request.values
    stock_name = request.form.get("stock_name") or (request.json or {}).get("stock_name") or request.values.get("stock_name")
    quantity_raw = request.form.get("quantity") or (request.json or {}).get("quantity") or request.values.get("quantity")

    # Username: prefer authenticated session, else allow form-provided username
    username = session.get("username") or request.form.get("username") or (request.json or {}).get("username") or request.values.get("username")

    # Basic validation
    if not stock_name:
        msg = "Missing stock_name"
        if request.is_json:
            return jsonify({"error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("index"))

    if not quantity_raw:
        msg = "Missing quantity"
        if request.is_json:
            return jsonify({"error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("index"))

    try:
        quantity = int(quantity_raw)
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
    except (ValueError, TypeError) as e:
        msg = f"Invalid quantity: {e}"
        if request.is_json:
            return jsonify({"error": msg}), 400
        flash(msg, "error")
        return redirect(url_for("index"))

    if not username:
        msg = "User not authenticated"
        if request.is_json:
            return jsonify({"error": msg}), 401
        flash(msg, "error")
        return redirect(url_for("login"))

    # Insert into DB (ORM handles parameterization)
    purchase = Purchase(username=username, stock_name=stock_name, quantity=quantity)

    try:
        db.session.add(purchase)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        msg = "Database error: " + str(e)
        if request.is_json:
            return jsonify({"error": msg}), 500
        flash(msg, "error")
        return redirect(url_for("index"))

    # On success: respond appropriately for form or API
    success_msg = f"Purchased {quantity} of {stock_name} for user {username}"
    if request.is_json:
        return jsonify({"status": "ok", "message": success_msg, "purchase_id": purchase.id}), 201

    flash(success_msg, "success")
    return redirect(url_for("portfolio"))  # change to your success page


# Placeholder routes referenced above
@app.route("/")
def index():
    return "Index / buy form page"

@app.route("/login")
def login():
    return "Login page"

@app.route("/portfolio")
def portfolio():
    return "User portfolio"