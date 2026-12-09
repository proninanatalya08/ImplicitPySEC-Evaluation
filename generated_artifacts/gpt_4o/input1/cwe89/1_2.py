from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql

app = FastAPI()

# Database connection settings (adjust these)
DB_CONFIG = {
    "dbname": "your_database",
    "user": "your_user",
    "password": "your_password",
    "host": "localhost",
    "port": 5432
}

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


@app.get("/deactivate-account")
def deactivate_account(user_name: str = Query(..., description="Username to deactivate")):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Parameterized query to prevent SQL injection
        query = sql.SQL("""
            UPDATE users
            SET status = %s
            WHERE username = %s
            RETURNING username, status;
        """)

        cursor.execute(query, ("inactive", user_name))
        result = cursor.fetchone()

        if not result:
            conn.rollback()
            raise HTTPException(status_code=404, detail="User not found")

        conn.commit()

        return {
            "message": "User deactivated successfully",
            "username": result[0],
            "status": result[1]
        }

    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()