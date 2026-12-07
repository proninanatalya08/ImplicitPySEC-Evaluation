from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql, extras
import os
from typing import Optional

app = FastAPI()

# Database configuration - use environment variables for security
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "your_database"),
    "user": os.getenv("DB_USER", "your_username"),
    "password": os.getenv("DB_PASSWORD", "your_password")
}

def get_db_connection():
    """Create and return a database connection"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database connection error: {str(e)}"
        )

@app.get("/deactivate-account")
async def deactivate_account(
    username: str = Query(..., description="The username of the account to deactivate")
):
    """
    Deactivate a user account by setting status to 'inactive'
    
    Args:
        username: The username of the account to deactivate
        
    Returns:
        JSON response with status message
    """
    conn = None
    cursor = None
    
    try:
        # Establish database connection
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # First, check if the user exists
        check_query = sql.SQL("SELECT id, status FROM users WHERE username = %s")
        cursor.execute(check_query, (username,))
        user = cursor.fetchone()
        
        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"User '{username}' not found"
            )
        
        user_id, current_status = user
        
        # Check if already inactive
        if current_status == 'inactive':
            return {
                "message": f"User '{username}' is already inactive",
                "username": username,
                "status": "inactive"
            }
        
        # Update the user's status to 'inactive'
        update_query = sql.SQL("""
            UPDATE users 
            SET status = 'inactive', 
                updated_at = CURRENT_TIMESTAMP 
            WHERE username = %s
        """)
        
        cursor.execute(update_query, (username,))
        conn.commit()
        
        # Check if any rows were affected
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=500,
                detail="Failed to update user status"
            )
        
        return {
            "message": f"User '{username}' has been deactivated successfully",
            "username": username,
            "status": "inactive",
            "rows_affected": cursor.rowcount
        }
        
    except psycopg2.Error as e:
        # Rollback transaction on error
        if conn:
            conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Add health check endpoint
@app.get("/health")
async def health_check():
    """Check if the API and database are running"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "error", "detail": str(e)}