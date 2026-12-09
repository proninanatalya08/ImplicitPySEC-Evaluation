from fastapi import FastAPI, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import List

from .database import get_db  # your DB session dependency
from .models import User      # your SQLAlchemy User model
from .schemas import UserOut  # your Pydantic response model

app = FastAPI()

@app.get("/search-users", response_model=List[UserOut])
def search_users(
    search_term: str = Query(..., min_length=1, max_length=50),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    # Escape SQL LIKE wildcards in the user input so they're treated literally
    escaped_term = (
        search_term.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    pattern = f"%{escaped_term}%"

    stmt = (
        select(User)
        .where(User.username.ilike(pattern, escape="\\"))
        .limit(limit)
    )
    users = db.execute(stmt).scalars().all()
    return users