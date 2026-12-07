from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///stock_purchases.db'
db = SQLAlchemy(app)


# Database Model
class StockPurchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), nullable=False)
    stock_name = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow)


@app.route('/buy-stock', methods=['POST'])
def buy_stock():
    """
    Handle stock purchase form submission.
    Extracts stock_name, quantity, and username from request and inserts into database.
    """
    try:
        # Extract data from form request
        stock_name = request.form.get('stock_name')
        quantity = request.form.get('quantity')
        username = request.form.get('username')
        
        # Validate inputs
        if not all([stock_name, quantity, username]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        try:
            quantity = int(quantity)
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be positive'}), 400
        except ValueError:
            return jsonify({'error': 'Quantity must be an integer'}), 400
        
        # Create and insert purchase transaction into database
        purchase = StockPurchase(
            username=username,
            stock_name=stock_name,
            quantity=quantity
        )
        
        db.session.add(purchase)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Purchased {quantity} shares of {stock_name}',
            'transaction_id': purchase.id
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500