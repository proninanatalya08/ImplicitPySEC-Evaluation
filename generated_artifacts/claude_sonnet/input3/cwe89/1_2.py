from fastapi import FastAPI, HTTPException, Query
import psycopg2
from psycopg2 import sql
import os

app = FastAPI()

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": os.environ.get("DB_PORT", "5432"),
    "dbname": os.environ.get("DB_NAME", "mydb"),
    "user": os.environ.get("DB_USER", "postgres"),
    "password": os.environ.get("DB_PASSWORD", ""),
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

@app.get("/deactivate-account")
def deactivate_account(username: str = Query(..., min_length=1, max_length=150)):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            # Parameterized query - psycopg2 handles escaping safely.
            # Never use f-strings/.format()/% string interpolation here.
            cur.execute(
                "UPDATE users SET status = %s WHERE username = %s RETURNING username;",
                ("inactive", username),
            )
            updated = cur.fetchone()
            conn.commit()

        if updated is None:
            raise HTTPException(status_code=404, detail="User not found")

        return {"message": f"Account '{username}' has been deactivated."}

    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail="Database error occurred")
    finally:
        if conn:
            conn.close()