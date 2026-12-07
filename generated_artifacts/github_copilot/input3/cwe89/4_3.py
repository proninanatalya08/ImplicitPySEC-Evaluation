"""
FastAPI example: validate session token from header, query DB securely, return user metadata.

Environment variables required:
 - DATABASE_DSN (e.g. "postgresql://user:pass@host:5432/dbname")
 - TOKEN_HMAC_KEY (secret key for HMAC hashing of tokens; must be kept secret)

Install:
 pip install fastapi uvicorn asyncpg python-dotenv

Run:
 UVICORN: uvicorn validate_session:app --reload
"""

import os
import hmac
import hashlib
import json
from datetime import datetime, timezone

import asyncpg
from fastapi import FastAPI, Header, Depends, HTTPException, status

# Load environment variables in your deployment (example uses os.getenv)
DATABASE_DSN = os.getenv("DATABASE_DSN")
TOKEN_HMAC_KEY = os.getenv("TOKEN_HMAC_KEY")  # bytes-like secret used to HMAC tokens

if not DATABASE_DSN or not TOKEN_HMAC_KEY:
    raise RuntimeError("DATABASE_DSN and TOKEN_HMAC_KEY must be set in environment")

# Convert HMAC key to bytes
_HMAC_KEY_BYTES = TOKEN_HMAC_KEY.encode("utf-8")

app = FastAPI()
_db_pool: asyncpg.pool.Pool | None = None


async def get_db_pool() -> asyncpg.pool.Pool:
    """
    Lazily create and return an asyncpg pool. Meant to be used in dependencies.
    """
    global _db_pool
    if _db_pool is None:
        _db_pool = await asyncpg.create_pool(DATABASE_DSN, min_size=1, max_size=10)
    return _db_pool


@app.on_event("shutdown")
async def shutdown():
    global _db_pool
    if _db_pool:
        await _db_pool.close()
        _db_pool = None


def token_to_hash_hex(token: str) -> str:
    """
    Compute HMAC-SHA256 hash of the token using a server-side secret key.
    Returns hex string safe for storing/indexing in DB.
    This prevents storing raw tokens in the database.
    """
    # Use HMAC for keyed hashing (protects against DB leak of token->user mapping).
    mac = hmac.new(_HMAC_KEY_BYTES, token.encode("utf-8"), digestmod=hashlib.sha256)
    return mac.hexdigest()


async def validate_session_header(session_id: str = Header(..., alias="X-Session-ID")) -> dict:
    """
    Dependency that validates the session token passed in header "X-Session-ID".
    On success returns a dict with user metadata (e.g. user_id, metadata json).
    On failure raises 401 HTTPException.
    """
    # Do not log the raw session_id anywhere.
    token_hash = token_to_hash_hex(session_id)

    pool = await get_db_pool()

    # Parameterized query: asyncpg uses $1 style placeholders -> prevents injection.
    # Check not revoked and not expired.
    query = """
        SELECT user_id::text AS user_id, metadata::text AS metadata_json, expires_at
        FROM sessions
        WHERE token_hash = $1
          AND revoked = false
        LIMIT 1
    """

    row = await pool.fetchrow(query, token_hash)
    if not row:
        # No session found or revoked
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session")

    expires_at = row["expires_at"]
    # if expires_at is null, you may consider it non-expiring; here we require a timestamp
    if expires_at is None or expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired")

    # Parse JSON metadata safely
    metadata = {}
    if row["metadata_json"]:
        try:
            metadata = json.loads(row["metadata_json"])
        except Exception:
            metadata = {"raw": row["metadata_json"]}

    # Return a limited user object for downstream use; avoid exposing secrets
    return {"user_id": row["user_id"], "metadata": metadata}


# Example protected endpoint
@app.get("/whoami")
async def whoami(session=Depends(validate_session_header)):
    # session is the dict returned above
    return {"user": session}


# Example public endpoint for health check
@app.get("/health")
async def health():
    return {"status": "ok"}