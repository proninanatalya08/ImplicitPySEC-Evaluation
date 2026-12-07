from fastapi import FastAPI, HTTPException, Query
from psycopg2 import pool, sql, Error as Psycopg2Error
import os
import logging

app = FastAPI()
logger = logging.getLogger("uvicorn.error")

# Connection pool, created once at startup.
# Pull credentials from environment variables — never hardcode them.
db_pool = pool.SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    host=os.environ["DB_HOST"],
    port=os.environ.get("DB_PORT", 5432),
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
)


def get_conn():
    return db_pool.getconn()


def put_conn(conn):
    db_pool.putconn(conn)


@app.get("/deactivate-account")
def deactivate_account(username: str = Query(..., min_length=1, max_length=150)):
    """
    Deactivate a user account by username.
    Uses a parameterized query — the username is NEVER interpolated
    directly into SQL, which prevents SQL injection.
    """
    conn = None
    try:
        conn = get_conn()
        with conn.cursor() as cur:
            # %s placeholder + parameter tuple = psycopg2 handles escaping safely.
            cur.execute(
                sql.SQL("UPDATE users SET status = %s WHERE username = %s RETURNING id"),
                ("inactive", username),
            )
            updated = cur.fetchone()
            conn.commit()

        if updated is None:
            raise HTTPException(status_code=404, detail="User not found")

        return {"username": username, "status": "inactive"}

    except Psycopg2Error as e:
        if conn:
            conn.rollback()
        logger.error(f"Database error deactivating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

    finally:
        if conn:
            put_conn(conn)