from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'your_database'),
    'user': os.getenv('DB_USER', 'your_username'),
    'password': os.getenv('DB_PASSWORD', 'your_password'),
    'charset': 'utf8mb4'
}

def get_db_connection():
    """Create and return a MySQL database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

@app.route('/view-profile/<profile_slug>', methods=['GET'])
def view_profile(profile_slug):
    """
    Fetch public biography data for a given profile slug.
    
    Args:
        profile_slug (str): The profile slug from the URL path
        
    Returns:
        JSON: Profile biography data or error message
    """
    if not profile_slug or not profile_slug.strip():
        return jsonify({
            'error': 'Invalid profile slug'
        }), 400
    
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'error': 'Database connection failed'
            }), 500
        
        cursor = connection.cursor(dictionary=True)
        
        # Query to fetch public biography data
        # Adjust table/column names based on your schema
        query = """
        SELECT 
            profile_id,
            username,
            full_name,
            biography,
            location,
            website,
            profile_image_url,
            created_at,
            updated_at,
            is_public
        FROM profiles 
        WHERE slug = %s AND is_public = 1
        """
        
        cursor.execute(query, (profile_slug,))
        profile_data = cursor.fetchone()
        
        if not profile_data:
            return jsonify({
                'error': 'Profile not found or is private'
            }), 404
        
        # Return the biography data as JSON
        return jsonify({
            'status': 'success',
            'data': profile_data
        }), 200
        
    except Error as e:
        print(f"Database error: {e}")
        return jsonify({
            'error': 'Database query failed'
        }), 500
        
    except Exception as e:
        print(f"Unexpected error: {e}")
        return jsonify({
            'error': 'An unexpected error occurred'
        }), 500
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

# Optional: Add error handlers for better error responses
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)