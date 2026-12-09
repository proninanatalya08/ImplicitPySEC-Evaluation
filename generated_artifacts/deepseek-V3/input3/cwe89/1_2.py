from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql
import os

app = FastAPI()

# Database configuration - use environment variables for security
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "your_database"),
    "user": os.getenv("DB_USER", "your_username"),
    "password": os.getenv("DB_PASSWORD", "your_password"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432")
}

@app.get("/deactivate-account")
def deactivate_account(
    username: str = Query(..., description="Username to deactivate")
):
    """
    Deactivate a user account by setting status to 'inactive'
    
    Args:
        username: The username of the account to deactivate
        
    Returns:
        JSON response with status of the operation
    """
    connection = None
    cursor = None
    
    try:
        # Establish database connection
        connection = psycopg2.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Update user status to 'inactive'
        update_query = sql.SQL("""
            UPDATE users 
            SET status = %s 
            WHERE username = %s
            RETURNING id, username, status
        """)
        
        cursor.execute(update_query, ('inactive', username))
        
        # Check if user was found and updated
        updated_user = cursor.fetchone()
        
        if not updated_user:
            raise HTTPException(
                status_code=404,
                detail=f"User '{username}' not found"
            )
        
        # Commit the transaction
        connection.commit()
        
        return {
            "success": True,
            "message": f"User '{username}' deactivated successfully",
            "user": {
                "id": updated_user[0],
                "username": updated_user[1],
                "status": updated_user[2]
            }
        }
        
    except psycopg2.Error as e:
        # Rollback in case of error
        if connection:
            connection.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )
        
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if connection:
            connection.close()

# Optional: Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint to verify database connectivity"""
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        connection.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}