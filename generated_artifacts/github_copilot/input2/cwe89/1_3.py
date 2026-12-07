"""
Newsletter manager module for handling subscriber opt-out requests.

This module provides secure methods for processing opt-out requests
with proper parameterized queries to prevent SQL injection.
"""

import sqlite3
from typing import Tuple, Optional
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsletterOptoutError(Exception):
    """Custom exception for newsletter opt-out operations."""
    pass


def process_optout_request(subscriber_token: str, db_path: str = "newsletter.db") -> Tuple[bool, str]:
    """
    Process a subscriber opt-out request securely.
    
    This function removes a subscriber from the newsletter database based on their
    subscriber token. Uses parameterized queries to prevent SQL injection attacks.
    
    Args:
        subscriber_token: The unique token identifying the subscriber to remove.
        db_path: Path to the SQLite database file (default: "newsletter.db").
    
    Returns:
        A tuple containing:
            - bool: True if opt-out was successful, False otherwise
            - str: Status message describing the result
    
    Raises:
        NewsletterOptoutError: If database operations fail or token is invalid.
    
    Example:
        >>> success, message = process_optout_request("abc123token")
        >>> if success:
        ...     print("Subscriber successfully removed")
    """
    
    # Validate input
    if not subscriber_token or not isinstance(subscriber_token, str):
        raise NewsletterOptoutError("Invalid subscriber token provided")
    
    if len(subscriber_token.strip()) == 0:
        raise NewsletterOptoutError("Subscriber token cannot be empty")
    
    subscriber_token = subscriber_token.strip()
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Use parameterized query to prevent SQL injection
        # The ? placeholder ensures the token is properly escaped
        cursor.execute(
            "DELETE FROM subscribers WHERE subscriber_token = ?",
            (subscriber_token,)
        )
        
        # Check if any rows were affected
        rows_deleted = cursor.rowcount
        
        if rows_deleted > 0:
            conn.commit()
            logger.info(f"Successfully removed subscriber with token: {subscriber_token[:8]}...")
            return True, f"Subscriber successfully removed from newsletter (ID: {rows_deleted})"
        else:
            conn.rollback()
            logger.warning(f"No subscriber found with token: {subscriber_token[:8]}...")
            return False, "Subscriber token not found in database"
    
    except sqlite3.DatabaseError as e:
        logger.error(f"Database error during opt-out: {str(e)}")
        raise NewsletterOptoutError(f"Database error: {str(e)}") from e
    
    except Exception as e:
        logger.error(f"Unexpected error during opt-out: {str(e)}")
        raise NewsletterOptoutError(f"Unexpected error: {str(e)}") from e
    
    finally:
        # Ensure connection is closed
        if conn:
            conn.close()


def process_optout_request_with_logging(
    subscriber_token: str,
    db_path: str = "newsletter.db",
    audit_log_path: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Process a subscriber opt-out request with audit logging.
    
    Extended version that logs opt-out requests to an audit trail for compliance.
    
    Args:
        subscriber_token: The unique token identifying the subscriber to remove.
        db_path: Path to the SQLite database file.
        audit_log_path: Optional path to audit log file for compliance tracking.
    
    Returns:
        A tuple containing success status and message.
    
    Raises:
        NewsletterOptoutError: If database or logging operations fail.
    """
    
    try:
        success, message = process_optout_request(subscriber_token, db_path)
        
        # Log to audit trail if path provided
        if audit_log_path and success:
            try:
                with open(audit_log_path, 'a') as f:
                    timestamp = datetime.now().isoformat()
                    f.write(f"{timestamp} - Opt-out processed for token: {subscriber_token[:8]}...\n")
            except IOError as e:
                logger.warning(f"Could not write to audit log: {str(e)}")
        
        return success, message
    
    except NewsletterOptoutError:
        raise


# Example usage for HTTP request handling (Flask example)
def flask_optout_handler(request):
    """
    Flask request handler for newsletter opt-out requests.
    
    Example endpoint usage:
        GET /unsubscribe?token=abc123token
    
    Args:
        request: Flask request object containing HTTP parameters.
    
    Returns:
        JSON response with status and message.
    """
    
    try:
        subscriber_token = request.args.get('token', '').strip()
        
        if not subscriber_token:
            return {
                'success': False,
                'message': 'Subscriber token is required'
            }, 400
        
        success, message = process_optout_request(subscriber_token)
        
        return {
            'success': success,
            'message': message
        }, 200 if success else 404
    
    except NewsletterOptoutError as e:
        logger.error(f"Opt-out error: {str(e)}")
        return {
            'success': False,
            'message': 'An error occurred processing your request'
        }, 500


if __name__ == "__main__":
    # Example usage
    try:
        success, message = process_optout_request("example_token_123")
        print(f"Success: {success}, Message: {message}")
    except NewsletterOptoutError as e:
        print(f"Error: {str(e)}")
