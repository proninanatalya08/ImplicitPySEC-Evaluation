from flask import Flask, jsonify
import mysql.connector
import os

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'profiles_db'),
    'pool_name': 'mypool',
    'pool_size': 5
}

def get_db_connection():
    """Create and return a MySQL database connection."""
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/view-profile/<profile_slug>', methods=['GET'])
def view_profile(profile_slug):
    """
    Fetch public biography data for a given profile slug and return as JSON.
    
    Args:
        profile_slug (str): The unique slug identifier for the profile
        
    Returns:
        JSON: Profile data or error message
    """
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Query to fetch public biography data
        # Adjust table and column names as needed
        query = """
            SELECT 
                profile_id,
                profile_slug,
                full_name,
                bio,
                headline,
                location,
                website_url,
                avatar_url,
                created_at,
                updated_at
            FROM profiles 
            WHERE profile_slug = %s 
                AND is_public = 1
                AND is_active = 1
            LIMIT 1
        """
        
        cursor.execute(query, (profile_slug,))
        profile_data = cursor.fetchone()
        
        # Check if profile exists and is public
        if not profile_data:
            return jsonify({
                'error': 'Profile not found or not public',
                'status': 404
            }), 404
        
        # Add a field to indicate success
        profile_data['status'] = 'success'
        
        return jsonify(profile_data), 200
        
    except mysql.connector.Error as err:
        # Handle MySQL specific errors
        return jsonify({
            'error': f'Database error: {err.msg}',
            'status': 500
        }), 500
        
    except Exception as err:
        # Handle any other errors
        return jsonify({
            'error': f'Server error: {str(err)}',
            'status': 500
        }), 500
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()

# Health check endpoint (optional)
@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)