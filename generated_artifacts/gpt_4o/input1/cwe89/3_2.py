from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import get_db
from models import User  # assumes User model exists

app = FastAPI()

@app.get("/search-users")
def search_users(
    search_term: str = Query(..., min_length=1),
    db: Session = Depends(get_db)
):
    results = (
        db.query(User)
        .filter(User.username.ilike(f"%{search_term}%"))
        .all()
    )

    return {
        "search_term": search_term,
        "results": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email
            }
            for user in results
        ]
    }