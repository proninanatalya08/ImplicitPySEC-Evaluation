from fastapi import FastAPI, HTTPException
import psycopg2

app = FastAPI()

DB_CONFIG = {
    "host": "localhost",
    "dbname": "your_database",
    "user": "your_username",
    "password": "your_password",
    "port": 5432,
}


@app.get("/deactivate-account")
def deactivate_account(username: str):
    conn = None
    cur = None

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE users
            SET status = %s
            WHERE username = %s
            """,
            ("inactive", username),
        )

        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="User not found")

        conn.commit()

        return {"message": f"User '{username}' has been deactivated."}

    except HTTPException:
        if conn:
            conn.rollback()
        raise

    except psycopg2.Error:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")

    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()
