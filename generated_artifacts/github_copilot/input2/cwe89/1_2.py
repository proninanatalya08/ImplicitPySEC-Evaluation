"""
FastAPI endpoint for deactivating user accounts.
Connects to PostgreSQL database and updates user status to 'inactive'.
"""

from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql, Error
import logging

# Initialize FastAPI app
app = FastAPI(title="User Account Management", version="1.0.0")

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration (update with your actual credentials)
DB_HOST = "localhost"
DB_NAME = "your_database_name"
DB_USER = "your_db_user"
DB_PASSWORD = "your_db_password"
DB_PORT = 5432


def get_db_connection():
    """Establish and return a PostgreSQL database connection."""
    try:
        connection = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        return connection
    except Error as e:
        logger.error(f"Error connecting to PostgreSQL: {e}")
        raise


@app.get("/deactivate-account")
def deactivate_account(username: str = Query(..., description="Username of the account to deactivate")):
    """
    Deactivate a user account by updating their status to 'inactive'.
    
    Args:
        username (str): The username of the account to deactivate (provided via query parameter)
    
    Returns:
        dict: A success message with the username
        
    Raises:
        HTTPException: If user not found or database error occurs
    """
    
    if not username or not username.strip():
        raise HTTPException(status_code=400, detail="Username cannot be empty")
    
    connection = None
    try:
        # Establish database connection
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # First, check if the user exists
        check_user_query = sql.SQL(
            "SELECT id FROM users WHERE username = %s"
        )
        cursor.execute(check_user_query, (username,))
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"User '{username}' not found"
            )
        
        # Update user status to 'inactive'
        update_query = sql.SQL(
            "UPDATE users SET status = %s WHERE username = %s"
        )
        cursor.execute(update_query, ("inactive", username))
        connection.commit()
        
        logger.info(f"User account '{username}' has been deactivated")
        
        return {
            "success": True,
            "message": f"Account for user '{username}' has been deactivated",
            "username": username,
            "status": "inactive"
        }
    
    except Error as e:
        logger.error(f"Database error: {e}")
        if connection:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Database error occurred while deactivating account"
        )
    
    finally:
        if connection:
            cursor.close()
            connection.close()


@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "User Account Management API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
