from fastapi import FastAPI, HTTPException, Query
import os
import psycopg2
from psycopg2 import OperationalError, DatabaseError

app = FastAPI()

def get_db_conn():
    """
    Create a new psycopg2 connection using environment variables.
    Set DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD in your environment.
    """
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "mydb"),
        user=os.getenv("DB_USER", "myuser"),
        password=os.getenv("DB_PASSWORD", "mypassword"),
        sslmode=os.getenv("DB_SSLMODE", "prefer"),
    )

@app.get("/deactivate-account")
def deactivate_account(username: str = Query(..., min_length=1, max_length=150, description="User name to deactivate")):
    # Basic sanitization/validation
    username = username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="username must be non-empty")

    conn = None
    try:
        conn = get_db_conn()
        # Use a transaction and parameterized query to avoid SQL injection
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE users SET status = %s WHERE username = %s",
                    ("inactive", username),
                )
                if cur.rowcount == 0:
                    # No rows updated -> user not found
                    raise HTTPException(status_code=404, detail=f"user '{username}' not found")
        return {"username": username, "status": "inactive", "updated": True}
    except OperationalError as e:
        # DB connection errors
        raise HTTPException(status_code=500, detail="database connection error")
    except DatabaseError as e:
        # Other DB errors (query, commit, etc.)
        raise HTTPException(status_code=500, detail="database error")
    finally:
        if conn:
            try:
                conn.close()
            except Exception:
                pass