from fastapi import FastAPI, HTTPException
import psycopg2
from psycopg2 import sql

app = FastAPI()

DB_CONFIG = {
    "host": "localhost",
    "dbname": "your_db",
    "user": "your_db_user",
    "password": "your_db_password",
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

@app.get("/deactivate-account")
def deactivate_account(username: str):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            # Parameterized query — never use string formatting/concatenation here
            cur.execute(
                "UPDATE users SET status = %s WHERE username = %s RETURNING username;",
                ("inactive", username),
            )
            updated = cur.fetchone()
            conn.commit()

            if updated is None:
                raise HTTPException(status_code=404, detail="User not found")

        return {"message": f"Account '{username}' deactivated"}

    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail="Database error") from e
    finally:
        if conn:
            conn.close()