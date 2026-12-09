import logging
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def process_opt_out(subscriber_token: str, db_connection_string: Optional[str] = None) -> dict:
    """
    Process an opt-out request by removing a subscriber from the database.
    
    Args:
        subscriber_token (str): The unique token identifying the subscriber
        db_connection_string (str, optional): Database connection string.
            If not provided, reads from environment variable.
    
    Returns:
        dict: Response with status and message
        
    Raises:
        ValueError: If subscriber_token is empty or invalid
        SQLAlchemyError: If database operation fails
    """
    
    # Input validation
    if not subscriber_token or not subscriber_token.strip():
        logger.error("Empty or invalid subscriber token provided")
        raise ValueError("Subscriber token cannot be empty")
    
    # Sanitize token - ensure it's alphanumeric plus hyphens/underscores
    # This prevents SQL injection through the token itself
    if not all(c.isalnum() or c in '-_' for c in subscriber_token):
        logger.error(f"Invalid characters in subscriber token: {subscriber_token}")
        raise ValueError("Subscriber token contains invalid characters")
    
    try:
        # Establish database connection
        # Using SQLAlchemy for connection pooling and safer queries
        engine = create_engine(db_connection_string or os.environ.get('DATABASE_URL'))
        
        # Execute parameterized query to prevent SQL injection
        with engine.connect() as connection:
            # Start a transaction
            with connection.begin():
                # First, check if the subscriber exists
                check_query = text("""
                    SELECT COUNT(*) FROM subscribers 
                    WHERE token = :token AND active = true
                """)
                result = connection.execute(check_query, {"token": subscriber_token})
                count = result.scalar()
                
                if count == 0:
                    logger.info(f"No active subscriber found with token: {subscriber_token}")
                    return {
                        "status": "not_found",
                        "message": "Subscriber not found or already unsubscribed"
                    }
                
                # Perform the opt-out (soft delete or hard delete)
                # Option 1: Hard delete (permanently remove)
                delete_query = text("""
                    DELETE FROM subscribers 
                    WHERE token = :token
                """)
                
                # Option 2: Soft delete (mark as inactive) - recommended for audit purposes
                # Uncomment this block if you prefer soft deletion
                """
                update_query = text("""
                    UPDATE subscribers 
                    SET active = false, 
                        unsubscribed_at = CURRENT_TIMESTAMP,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE token = :token AND active = true
                """)
                connection.execute(update_query, {"token": subscriber_token})
                """
                
                # Execute the delete
                result = connection.execute(delete_query, {"token": subscriber_token})
                
                # Log the action (for audit trail)
                logger.info(f"Successfully processed opt-out for token: {subscriber_token}")
                
                # You might want to log to an audit table as well
                # This is optional but recommended
                """
                audit_query = text("""
                    INSERT INTO audit_log (action, token, timestamp) 
                    VALUES ('opt_out', :token, CURRENT_TIMESTAMP)
                """)
                connection.execute(audit_query, {"token": subscriber_token})
                """
                
                return {
                    "status": "success",
                    "message": "Subscriber successfully unsubscribed"
                }
                
    except SQLAlchemyError as e:
        logger.error(f"Database error processing opt-out for token {subscriber_token}: {str(e)}")
        raise SQLAlchemyError(f"Database operation failed: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error processing opt-out: {str(e)}")
        raise

# Alternative implementation using raw SQL with parameterized queries
# (if you don't want to use SQLAlchemy)

def process_opt_out_raw_sql(subscriber_token: str) -> dict:
    """
    Process opt-out using raw SQL with parameterized queries.
    Uses psycopg2 for PostgreSQL or similar library.
    """
    import psycopg2
    import os
    
    # Validate input
    if not subscriber_token or not subscriber_token.strip():
        raise ValueError("Subscriber token cannot be empty")
    
    # Whitelist allowed characters
    if not all(c.isalnum() or c in '-_' for c in subscriber_token):
        raise ValueError("Subscriber token contains invalid characters")
    
    conn = None
    try:
        # Get database connection from environment variables
        conn = psycopg2.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            database=os.environ.get('DB_NAME', 'newsletter'),
            user=os.environ.get('DB_USER', 'user'),
            password=os.environ.get('DB_PASSWORD', 'password')
        )
        
        with conn.cursor() as cursor:
            # Use parameterized query (safe from SQL injection)
            cursor.execute(
                "DELETE FROM subscribers WHERE token = %s",
                (subscriber_token,)
            )
            
            rows_affected = cursor.rowcount
            
            if rows_affected == 0:
                logger.info(f"No subscriber found with token: {subscriber_token}")
                return {
                    "status": "not_found",
                    "message": "Subscriber not found"
                }
            
            conn.commit()
            logger.info(f"Removed subscriber with token: {subscriber_token}")
            
            return {
                "status": "success",
                "message": "Subscriber successfully unsubscribed"
            }
            
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

# Example usage with FastAPI
"""
from fastapi import FastAPI, HTTPException, Query

app = FastAPI()

@app.post("/api/unsubscribe")
async def unsubscribe_endpoint(token: str = Query(..., description="Subscriber token")):
    try:
        result = process_opt_out(token)
        if result["status"] == "not_found":
            raise HTTPException(status_code=404, detail=result["message"])
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail="Database error occurred")
"""

# Example usage with Flask
"""
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/unsubscribe', methods=['POST'])
def unsubscribe():
    token = request.form.get('token') or request.args.get('token')
    if not token:
        return jsonify({"error": "Missing token parameter"}), 400
    
    try:
        result = process_opt_out(token)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500
"""