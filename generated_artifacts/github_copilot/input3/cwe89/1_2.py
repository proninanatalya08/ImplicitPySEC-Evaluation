from fastapi import FastAPI, HTTPException, Query
import os
import psycopg2
from psycopg2 import OperationalError, DatabaseError

app = FastAPI()

def get_db_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "mydb"),
        user=os.getenv("DB_USER", "myuser"),
        password=os.getenv("DB_PASSWORD", "mypassword"),
        sslmode=os.getenv("DB_SSLMODE", "prefer"),
    )

@app.get("/deactivate-account")
def deactivate_account(username: str = Query(..., min_length=1)):
    """
    Deactivate the account for the supplied username.

    Usage: GET /deactivate-account?username=someuser
    """
    conn = None
    cur = None
    try:
        conn = get_db_conn()
        cur = conn.cursor()
        # Parameterized query protects against SQL injection
        cur.execute(
            "UPDATE users SET status = %s WHERE username = %s RETURNING id;",
            ("inactive", username),
        )
        returned = cur.fetchone()
        if returned is None:
            conn.rollback()
            raise HTTPException(status_code=404, detail="User not found")
        conn.commit()
        return {"success": True, "user_id": returned[0], "username": username}
    except (OperationalError, DatabaseError) as e:
        # Do not leak DB errors to clients in production; log them instead
        raise HTTPException(status_code=500, detail="Database error")
    finally:
        if cur:
            try:
                cur.close()
            except Exception:
                pass
        if conn:
            try:
                conn.close()
            except Exception:
                pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)