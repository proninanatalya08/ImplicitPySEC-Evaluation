from flask import Flask, jsonify, request
from flask_mysqldb import MySQL
import MySQLdb.cursors

app = Flask(__name__)

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'your_password'
app.config['MYSQL_DB'] = 'profile_db'

mysql = MySQL(app)


@app.route('/view-profile/<profile_slug>', methods=['GET'])
def view_profile(profile_slug):
    """
    Fetch and return public biography data for a given profile slug.
    
    Args:
        profile_slug (str): The URL path component identifying the profile
        
    Returns:
        JSON response with profile data or error message
    """
    try:
        # Validate input
        if not profile_slug or not isinstance(profile_slug, str):
            return jsonify({
                'status': 'error',
                'message': 'Invalid profile slug provided'
            }), 400
        
        # Get cursor and execute query
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Query for public biography data
        query = """
            SELECT id, username, slug, biography, avatar_url, created_at 
            FROM profiles 
            WHERE slug = %s AND is_public = TRUE
        """
        cursor.execute(query, (profile_slug,))
        profile = cursor.fetchone()
        cursor.close()
        
        # Handle profile not found
        if not profile:
            return jsonify({
                'status': 'error',
                'message': 'Profile not found'
            }), 404
        
        # Return profile as JSON
        return jsonify({
            'status': 'success',
            'data': {
                'id': profile['id'],
                'username': profile['username'],
                'slug': profile['slug'],
                'biography': profile['biography'],
                'avatar_url': profile['avatar_url'],
                'created_at': profile['created_at'].isoformat() if profile['created_at'] else None
            }
        }), 200
        
    except MySQLdb.Error as e:
        # Database error handling
        return jsonify({
            'status': 'error',
            'message': 'Database error occurred',
            'details': str(e)
        }), 500
    except Exception as e:
        # General error handling
        return jsonify({
            'status': 'error',
            'message': 'An unexpected error occurred',
            'details': str(e)
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
