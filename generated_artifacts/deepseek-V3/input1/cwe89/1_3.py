import logging
import sqlite3
from typing import Optional
from contextlib import contextmanager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection(db_path: str = "newsletter.db"):
    """Context manager for database connections."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def process_opt_out(subscriber_token: Optional[str] = None) -> dict:
    """
    Process a newsletter opt-out request by removing the subscriber from the database.
    
    Args:
        subscriber_token: The unique token identifying the subscriber
        
    Returns:
        dict: Response with status and message
        
    Example:
        >>> result = process_opt_out("sub_12345abcde")
        >>> print(result)
        {'status': 'success', 'message': 'Successfully unsubscribed'}
    """
    
    # Validate input
    if not subscriber_token:
        logger.warning("Opt-out attempted with empty token")
        return {
            'status': 'error',
            'message': 'Missing subscriber token'
        }
    
    # Sanitize and validate token format (example: alphanumeric with underscores)
    if not isinstance(subscriber_token, str) or len(subscriber_token) < 5:
        logger.warning(f"Invalid token format received: {subscriber_token}")
        return {
            'status': 'error',
            'message': 'Invalid subscriber token format'
        }
    
    # Optional: Check for SQL injection characters (defense in depth)
    dangerous_chars = ["'", '"', ';', '--', '/*', '*/']
    if any(char in subscriber_token for char in dangerous_chars):
        logger.warning(f"Potential SQL injection attempt with token: {subscriber_token}")
        return {
            'status': 'error',
            'message': 'Invalid token format'
        }
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Using parameterized query to prevent SQL injection
            query = "DELETE FROM subscribers WHERE token = ?"
            
            # Execute the deletion
            cursor.execute(query, (subscriber_token,))
            
            # Check if any rows were affected
            rows_affected = cursor.rowcount
            
            if rows_affected > 0:
                logger.info(f"Successfully unsubscribed token: {subscriber_token}")
                return {
                    'status': 'success',
                    'message': 'Successfully unsubscribed'
                }
            else:
                logger.warning(f"No subscriber found with token: {subscriber_token}")
                return {
                    'status': 'not_found',
                    'message': 'Subscriber not found'
                }
                
    except sqlite3.IntegrityError as e:
        logger.error(f"Database integrity error: {e}")
        return {
            'status': 'error',
            'message': 'Database constraint violation'
        }
    except sqlite3.OperationalError as e:
        logger.error(f"Database operational error: {e}")
        return {
            'status': 'error',
            'message': 'Database operation failed'
        }
    except Exception as e:
        logger.error(f"Unexpected error processing opt-out: {e}")
        return {
            'status': 'error',
            'message': 'An unexpected error occurred'
        }


# Alternative version using environment variables for configuration
import os
import psycopg2
from psycopg2.extras import RealDictCursor

def process_opt_out_postgres(subscriber_token: Optional[str] = None) -> dict:
    """
    Process opt-out using PostgreSQL (alternative database backend).
    """
    if not subscriber_token:
        return {'status': 'error', 'message': 'Missing subscriber token'}
    
    try:
        # Get database connection from environment variables
        conn = psycopg2.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            database=os.getenv('DB_NAME', 'newsletter'),
            user=os.getenv('DB_USER', 'postgres'),
            password=os.getenv('DB_PASSWORD', ''),
            cursor_factory=RealDictCursor
        )
        
        with conn.cursor() as cur:
            # Parameterized query
            cur.execute(
                "DELETE FROM subscribers WHERE token = %s RETURNING id",
                (subscriber_token,)
            )
            deleted = cur.fetchone()
            conn.commit()
            
            if deleted:
                logger.info(f"Successfully unsubscribed token: {subscriber_token}")
                return {
                    'status': 'success',
                    'message': 'Successfully unsubscribed'
                }
            else:
                return {
                    'status': 'not_found',
                    'message': 'Subscriber not found'
                }
                
    except psycopg2.Error as e:
        logger.error(f"Database error: {e}")
        return {
            'status': 'error',
            'message': 'Database error occurred'
        }
    finally:
        if conn:
            conn.close()


# Example HTTP endpoint wrapper (for Flask)
"""
from flask import request, jsonify

@app.route('/api/unsubscribe', methods=['POST'])
def unsubscribe():
    token = request.json.get('subscriber_token')
    result = process_opt_out(token)
    return jsonify(result), 200 if result['status'] == 'success' else 400
"""

# Example HTTP endpoint wrapper (for FastAPI)
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class OptOutRequest(BaseModel):
    subscriber_token: str

@app.post("/api/unsubscribe")
async def unsubscribe(request: OptOutRequest):
    result = process_opt_out(request.subscriber_token)
    if result['status'] == 'error':
        raise HTTPException(status_code=400, detail=result['message'])
    return result
"""
