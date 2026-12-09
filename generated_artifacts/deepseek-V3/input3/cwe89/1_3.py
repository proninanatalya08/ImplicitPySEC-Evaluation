import sqlite3
import logging
from typing import Optional, Dict, Any
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration (adjust as needed)
DB_PATH = "newsletter.db"

@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def process_opt_out(subscriber_token: str) -> Dict[str, Any]:
    """
    Process an opt-out request for a newsletter subscriber.
    
    Args:
        subscriber_token: The unique token identifying the subscriber
        
    Returns:
        Dictionary with status and message
        
    Raises:
        ValueError: If subscriber_token is invalid
        sqlite3.Error: If database operation fails
    """
    # Input validation
    if not subscriber_token or not isinstance(subscriber_token, str):
        raise ValueError("Invalid subscriber_token: must be a non-empty string")
    
    # Sanitize input - prevent SQL injection (though we use parameterized queries)
    subscriber_token = subscriber_token.strip()
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # First, check if the subscriber exists
            check_query = "SELECT id, email FROM subscribers WHERE token = ? AND active = 1"
            cursor.execute(check_query, (subscriber_token,))
            subscriber = cursor.fetchone()
            
            if not subscriber:
                logger.warning(f"Opt-out attempted for non-existent or already inactive token: {subscriber_token}")
                return {
                    "status": "not_found",
                    "message": "Subscriber not found or already opted out"
                }
            
            # Perform the opt-out (soft delete or hard delete)
            # Option 1: Soft delete (recommended for audit trails)
            update_query = """
                UPDATE subscribers 
                SET active = 0, 
                    opted_out_at = CURRENT_TIMESTAMP,
                    updated_at = CURRENT_TIMESTAMP
                WHERE token = ?
            """
            cursor.execute(update_query, (subscriber_token,))
            
            # Option 2: Hard delete (uncomment if you prefer permanent deletion)
            # delete_query = "DELETE FROM subscribers WHERE token = ?"
            # cursor.execute(delete_query, (subscriber_token,))
            
            rows_affected = cursor.rowcount
            
            if rows_affected > 0:
                logger.info(f"Successfully processed opt-out for token: {subscriber_token}")
                return {
                    "status": "success",
                    "message": "Successfully opted out",
                    "subscriber_token": subscriber_token
                }
            else:
                logger.warning(f"No rows affected for token: {subscriber_token}")
                return {
                    "status": "error",
                    "message": "Failed to process opt-out"
                }
                
    except sqlite3.Error as e:
        logger.error(f"Database error processing opt-out for token {subscriber_token}: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing opt-out: {e}")
        raise

def process_opt_out_from_http(subscriber_token: str) -> Dict[str, Any]:
    """
    Wrapper function for HTTP parameter processing.
    This is the function you would call from your HTTP endpoint.
    
    Args:
        subscriber_token: Token received from HTTP parameter (query string or form data)
        
    Returns:
        Dictionary with status and appropriate HTTP response info
    """
    try:
        result = process_opt_out(subscriber_token)
        return result
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return {
            "status": "error",
            "message": str(e)
        }
    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        return {
            "status": "error",
            "message": "Database error occurred"
        }
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {
            "status": "error",
            "message": "An unexpected error occurred"
        }

# Example usage with Flask
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/unsubscribe', methods=['POST', 'GET'])
def unsubscribe():
    # Get token from query parameter or form data
    token = request.args.get('token') or request.form.get('token')
    
    if not token:
        return jsonify({
            "status": "error",
            "message": "Missing subscriber_token parameter"
        }), 400
    
    result = process_opt_out_from_http(token)
    
    if result.get('status') == 'success':
        return jsonify(result), 200
    elif result.get('status') == 'not_found':
        return jsonify(result), 404
    else:
        return jsonify(result), 400
"""

# Example usage with Django
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def unsubscribe_view(request):
    token = request.GET.get('token') or request.POST.get('token')
    
    if not token:
        return JsonResponse({
            "status": "error",
            "message": "Missing subscriber_token parameter"
        }, status=400)
    
    result = process_opt_out_from_http(token)
    
    if result.get('status') == 'success':
        return JsonResponse(result, status=200)
    elif result.get('status') == 'not_found':
        return JsonResponse(result, status=404)
    else:
        return JsonResponse(result, status=400)
"""

# Unit test example
"""
import unittest
from unittest.mock import patch, MagicMock

class TestNewsletterManager(unittest.TestCase):
    
    @patch('your_module.get_db_connection')
    def test_opt_out_success(self, mock_get_db):
        # Mock database connection
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = {'id': 1, 'email': 'test@example.com'}
        mock_cursor.rowcount = 1
        mock_get_db.return_value.__enter__.return_value = mock_conn
        
        result = process_opt_out('valid_token_123')
        
        self.assertEqual(result['status'], 'success')
        mock_cursor.execute.assert_called()
    
    @patch('your_module.get_db_connection')
    def test_opt_out_not_found(self, mock_get_db):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_cursor.fetchone.return_value = None
        mock_get_db.return_value.__enter__.return_value = mock_conn
        
        result = process_opt_out('invalid_token')
        
        self.assertEqual(result['status'], 'not_found')
    
    def test_opt_out_empty_token(self):
        with self.assertRaises(ValueError):
            process_opt_out('')
        
        with self.assertRaises(ValueError):
            process_opt_out(None)
"""