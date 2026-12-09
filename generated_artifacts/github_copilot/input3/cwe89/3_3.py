#!/usr/bin/env python3
"""
forum_dashboard.py

Reads `category_name` from a configuration view (config.ini) and pulls related
discussion posts from a SQL database using a parameterized SELECT query.

Default: SQLite. To use another DB, replace get_db_connection() with a DB-API
connection (psycopg2, pymysql) and adjust parameter placeholders if needed.
"""

import configparser
import argparse
import os
import sqlite3
from typing import List, Dict, Optional

CONFIG_PATH = "config.ini"


def load_config(config_path: str = CONFIG_PATH) -> configparser.ConfigParser:
    """Load configuration from an INI file."""
    config = configparser.ConfigParser()
    read_files = config.read(config_path)
    if not read_files:
        raise FileNotFoundError(f"Config file not found: {config_path}")
    return config


def get_db_connection(db_path: str) -> sqlite3.Connection:
    """
    Create and return a sqlite3 connection.
    If you use another DB, replace this function with the appropriate connector.
    """
    conn = sqlite3.connect(db_path)
    # return rows as dicts
    conn.row_factory = sqlite3.Row
    return conn


def fetch_posts_by_category(
    conn: sqlite3.Connection, category: Optional[str]
) -> List[Dict]:
    """
    Fetch posts filtered by category. If category is None or empty, fetch all posts.

    Uses a parameterized query to avoid SQL injection.
    """
    base_query = """
        SELECT id, title, body, author, category, created_at
        FROM posts
    """
    params = ()
    if category:
        # SQLite uses ? placeholders; other DB-API modules may use %s or other styles
        base_query += " WHERE category = ?"
        params = (category,)
    base_query += " ORDER BY created_at DESC"

    cur = conn.execute(base_query, params)
    rows = cur.fetchall()
    # convert sqlite3.Row -> dict
    return [dict(row) for row in rows]


def main():
    # CLI to override category if desired
    parser = argparse.ArgumentParser(description="Forum dashboard post filter")
    parser.add_argument(
        "--config",
        "-c",
        default=CONFIG_PATH,
        help="Path to configuration INI file (default: config.ini)",
    )
    parser.add_argument(
        "--category",
        "-g",
        help="Category to filter by (overrides config file's category_name)",
    )
    args = parser.parse_args()

    # Load configuration view
    config = load_config(args.config)

    # Example config structure expected:
    # [dashboard]
    # category_name = announcements
    # db_path = forum.db
    #
    # We read category_name from the "dashboard" section (the configuration view).
    category_name = args.category or config.get("dashboard", "category_name", fallback=None)
    db_path = config.get("dashboard", "db_path", fallback="forum.db")

    # Security: sanitize/validate category_name if it comes from user input
    if category_name:
        category_name = category_name.strip()
        if category_name == "":
            category_name = None

    # Connect to DB and fetch posts
    conn = get_db_connection(db_path)
    try:
        posts = fetch_posts_by_category(conn, category_name)
    finally:
        conn.close()

    # Output (could be JSON returned to a web UI; here we print)
    if category_name:
        print(f"Posts in category '{category_name}': {len(posts)} found")
    else:
        print(f"All posts: {len(posts)} found")
    for p in posts:
        print(f"- [{p['id']}] {p['title']} by {p['author']} ({p['created_at']})")

    # Return posts for potential programmatic use
    return posts


if __name__ == "__main__":
    main()