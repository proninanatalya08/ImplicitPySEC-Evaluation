from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql
from psycopg2.extras import RealDictCursor
import os

app = FastAPI()

# Database configuration - use environment variables for security
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "your_database"),
    "user": os.getenv("DB_USER", "your_user"),
    "password": os.getenv("DB_PASSWORD", "your_password")
}

def get_db_connection():
    """Create and return a database connection."""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except psycopg2.Error as e:
        raise HTTPException(status_code=500, detail=f"Database connection error: {str(e)}")

@app.get("/deactivate-account")
async def deactivate_account(
    user_name: str = Query(..., description="The username of the account to deactivate")
):
    """
    Deactivate a user account by setting their status to 'inactive'.
    
    Args:
        user_name: The username to deactivate
        
    Returns:
        dict: Status message indicating success or failure
    """
    conn = None
    cursor = None
    
    try:
        # Establish database connection
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Update user status to 'inactive'
        update_query = sql.SQL("""
            UPDATE users 
            SET status = 'inactive', updated_at = CURRENT_TIMESTAMP 
            WHERE username = %s
            RETURNING id, username, status
        """)
        
        cursor.execute(update_query, (user_name,))
        updated_user = cursor.fetchone()
        
        # Commit the transaction
        conn.commit()
        
        # Check if user was found and updated
        if updated_user is None:
            raise HTTPException(
                status_code=404, 
                detail=f"User '{user_name}' not found"
            )
        
        return {
            "message": f"Account deactivated successfully",
            "user": {
                "id": updated_user[0],
                "username": updated_user[1],
                "status": updated_user[2]
            }
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except psycopg2.Error as e:
        # Rollback transaction on database error
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
    except Exception as e:
        # Rollback transaction on any other error
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# Optional: Add a health check endpoint
@app.get("/health")
async def health_check():
    """Check if the API is running and database is accessible."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}