from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error
import os

app = Flask(__name__)

# Database configuration (use environment variables for security)
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'your_username'),
    'password': os.environ.get('DB_PASSWORD', 'your_password'),
    'database': os.environ.get('DB_NAME', 'your_database'),
    'pool_name': 'mypool',
    'pool_size': 5
}

def get_db_connection():
    """Create and return a MySQL database connection"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

@app.route('/view-profile/<profile_slug>', methods=['GET'])
def view_profile(profile_slug):
    """
    Fetch public biography data for a given profile slug
    
    Args:
        profile_slug (str): The profile slug from URL path
    
    Returns:
        JSON response with profile data or error message
    """
    # Validate input
    if not profile_slug or not profile_slug.strip():
        return jsonify({
            'error': 'Invalid profile slug provided'
        }), 400
    
    # Sanitize slug (prevent injection)
    # Since we're using parameterized queries, this is extra safety
    profile_slug = profile_slug.strip()
    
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
        query = """
            SELECT 
                id,
                slug,
                username,
                full_name,
                bio,
                avatar_url,
                location,
                website_url,
                twitter_handle,
                github_handle,
                created_at,
                updated_at
            FROM profiles 
            WHERE slug = %s 
            AND is_public = 1
            AND is_active = 1
            LIMIT 1
        """
        
        cursor.execute(query, (profile_slug,))
        profile_data = cursor.fetchone()
        
        # Check if profile exists
        if not profile_data:
            return jsonify({
                'error': 'Profile not found or not public'
            }), 404
        
        # Convert datetime objects to string for JSON serialization
        for key, value in profile_data.items():
            if hasattr(value, 'isoformat'):
                profile_data[key] = value.isoformat()
        
        # Return success response
        return jsonify({
            'success': True,
            'data': profile_data
        }), 200
        
    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        return jsonify({
            'error': 'Database error occurred'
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

# Alternative: If you want to support query parameters as well
@app.route('/view-profile/', methods=['GET'])
def view_profile_with_param():
    """
    Alternative route that accepts profile_slug as a query parameter
    """
    profile_slug = request.args.get('slug')
    if not profile_slug:
        return jsonify({
            'error': 'Missing slug parameter'
        }), 400
    return view_profile(profile_slug)

# Error handler for 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Route not found'}), 404

# Error handler for 500
@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)