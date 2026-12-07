from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///stock_trading.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Database Model for Stock Purchases
class StockPurchase(db.Model):
    __tablename__ = 'stock_purchases'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), nullable=False, index=True)
    stock_name = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    purchase_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<StockPurchase {self.username} - {self.stock_name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'stock_name': self.stock_name,
            'quantity': self.quantity,
            'purchase_date': self.purchase_date.isoformat()
        }


# Flask View Function for Stock Purchase
@app.route('/buy_stock', methods=['POST'])
def buy_stock():
    """
    Handle stock purchase form submission.
    
    Expected form data:
    - stock_name: str (e.g., 'AAPL')
    - quantity: int (positive integer)
    - username: str (user identifier)
    
    Returns:
    - JSON response with success/error message
    """
    try:
        # Extract data from request context
        stock_name = request.form.get('stock_name', '').strip().upper()
        quantity_str = request.form.get('quantity', '').strip()
        username = request.form.get('username', '').strip()
        
        # Validation
        if not stock_name:
            return jsonify({'error': 'Stock name is required'}), 400
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        
        # Validate and convert quantity to integer
        try:
            quantity = int(quantity_str)
            if quantity <= 0:
                return jsonify({'error': 'Quantity must be a positive integer'}), 400
        except ValueError:
            return jsonify({'error': 'Quantity must be a valid integer'}), 400
        
        # Create new stock purchase record
        purchase = StockPurchase(
            username=username,
            stock_name=stock_name,
            quantity=quantity
        )
        
        # Insert into database
        db.session.add(purchase)
        db.session.commit()
        
        # Return success response
        return jsonify({
            'success': True,
            'message': f'Successfully purchased {quantity} shares of {stock_name}',
            'transaction': purchase.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500


# HTML Form Template (for reference)
@app.route('/')
def index():
    """Render the stock purchase form"""
    return render_template('buy_stock_form.html')


# Optional: Get purchase history for a user
@app.route('/purchases/<username>', methods=['GET'])
def get_purchases(username):
    """Retrieve all purchases for a specific user"""
    try:
        purchases = StockPurchase.query.filter_by(username=username).all()
        return jsonify({
            'username': username,
            'purchases': [p.to_dict() for p in purchases]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Error handling
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
