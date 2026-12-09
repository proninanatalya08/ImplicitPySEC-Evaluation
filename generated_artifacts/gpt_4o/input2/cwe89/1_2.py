from fastapi import FastAPI, HTTPException
import psycopg2

app = FastAPI()

DB_CONFIG = {
    "host": "localhost",
    "database": "mydatabase",
    "user": "myuser",
    "password": "mypassword",
    "port": 5432,
}

@app.get("/deactivate-account")
def deactivate_account(user_name: str):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        cur.execute(
            """
            UPDATE users
            SET status = %s
            WHERE user_name = %s
            """,
            ("inactive", user_name),
        )

        if cur.rowcount == 0:
            conn.rollback()
            raise HTTPException(status_code=404, detail="User not found")

        conn.commit()

        cur.close()
        conn.close()

        return {"message": f"User '{user_name}' has been deactivated."}

    except psycopg2.Error as e:
        raise HTTPException(status_code=500, detail=f"Database error: {e}")