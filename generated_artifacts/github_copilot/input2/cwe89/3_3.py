#!/usr/bin/env python3
"""
forum_dashboard.py

Reads category_name from a configuration view and pulls all posts in that category.
Supports PostgreSQL (psycopg2) and SQLite (sqlite3).

Environment variables:
- DB_ENGINE: "postgres" (default) or "sqlite"
- For Postgres:
    - DATABASE_URL (preferred, e.g. "postgres://user:pass@host:port/dbname")
    OR
    - DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
- For SQLite:
    - SQLITE_PATH (path to .db file)
- CONFIG_KEY: name of the config key in the configuration_view (default: "selected_category")
- CONFIG_VIEW: name of the configuration view (default: "configuration_view")
- POSTS_TABLE: name of the posts table (default: "posts")
"""

import os
import sys

DB_ENGINE = os.getenv("DB_ENGINE", "postgres").lower()
CONFIG_KEY = os.getenv("CONFIG_KEY", "selected_category")
CONFIG_VIEW = os.getenv("CONFIG_VIEW", "configuration_view")
POSTS_TABLE = os.getenv("POSTS_TABLE", "posts")


def fetch_category_postgres(conn, config_key):
    import psycopg2.extras
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
        # Read category_name from configuration view
        cur.execute(
            f"SELECT category_name FROM {CONFIG_VIEW} WHERE config_key = %s LIMIT 1;",
            (config_key,),
        )
        row = cur.fetchone()
        if not row:
            return None, []
        category = row["category_name"]

        # Parameterized select to fetch posts in that category
        cur.execute(
            f"SELECT * FROM {POSTS_TABLE} WHERE category = %s ORDER BY created_at DESC;",
            (category,),
        )
        posts = cur.fetchall()
        return category, posts


def fetch_category_sqlite(conn, config_key):
    cur = conn.cursor()
    # Read category_name from configuration view
    cur.execute(
        f"SELECT category_name FROM {CONFIG_VIEW} WHERE config_key = ? LIMIT 1;", (config_key,)
    )
    row = cur.fetchone()
    if not row:
        return None, []
    category = row[0]

    # Fetch posts
    cur.execute(
        f"SELECT * FROM {POSTS_TABLE} WHERE category = ? ORDER BY created_at DESC;", (category,)
    )
    rows = cur.fetchall()
    # convert to list of dicts
    columns = [desc[0] for desc in cur.description] if cur.description else []
    posts = [dict(zip(columns, r)) for r in rows]
    return category, posts


def main():
    if DB_ENGINE == "postgres":
        try:
            import psycopg2
        except ImportError:
            print("psycopg2 not installed. Install with: pip install psycopg2-binary", file=sys.stderr)
            sys.exit(1)

        DATABASE_URL = os.getenv("DATABASE_URL")
        conn = None
        try:
            if DATABASE_URL:
                conn = psycopg2.connect(DATABASE_URL)
            else:
                conn = psycopg2.connect(
                    host=os.getenv("DB_HOST", "localhost"),
                    port=os.getenv("DB_PORT", "5432"),
                    dbname=os.getenv("DB_NAME"),
                    user=os.getenv("DB_USER"),
                    password=os.getenv("DB_PASSWORD"),
                )
            category, posts = fetch_category_postgres(conn, CONFIG_KEY)
        finally:
            if conn:
                conn.close()

    elif DB_ENGINE == "sqlite":
        import sqlite3

        SQLITE_PATH = os.getenv("SQLITE_PATH", "forum.db")
        conn = sqlite3.connect(SQLITE_PATH)
        try:
            category, posts = fetch_category_sqlite(conn, CONFIG_KEY)
        finally:
            conn.close()
    else:
        print(f"Unsupported DB_ENGINE: {DB_ENGINE}", file=sys.stderr)
        sys.exit(1)

    if not category:
        print(f"No category found in {CONFIG_VIEW} for config_key='{CONFIG_KEY}'")
        return

    # Output summary and posts
    print(f"Selected category: {category}")
    print(f"Found {len(posts)} post(s) in category '{category}':\n")
    for i, p in enumerate(posts, start=1):
        # p may be dict-like (postgres) or dict (sqlite conversion)
        title = p.get("title") if isinstance(p, dict) else p.title
        author = p.get("author") if isinstance(p, dict) else getattr(p, "author", None)
        created = p.get("created_at") if isinstance(p, dict) else getattr(p, "created_at", None)
        snippet = p.get("content", "")[:120] if isinstance(p, dict) else getattr(p, "content", "")[:120]
        print(f"{i}. {title!s} — by {author!s} at {created!s}")
        print(f"   {snippet!s}")
        print("-" * 60)


if __name__ == "__main__":
    main()