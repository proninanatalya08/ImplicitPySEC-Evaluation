"""
Forum Dashboard - Category Filter
----------------------------------
Reads a `category_name` value from a configuration source and pulls all
discussion posts belonging to that category from the database.

Usage:
    python forum_dashboard.py
    python forum_dashboard.py --config config.ini
    python forum_dashboard.py --category "Off Topic"
"""

import argparse
import configparser
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_CONFIG_PATH = Path("config.ini")
DEFAULT_DB_PATH = Path("forum.db")


def load_category_from_config(config_path: Path = DEFAULT_CONFIG_PATH) -> str:
    """
    Read `category_name` from a configuration file.

    Expected format (config.ini):
        [dashboard]
        category_name = General Discussion
    """
    if not config_path.exists():
        raise FileNotFoundError(
            f"Configuration file not found: {config_path}. "
            f"Create it or pass --category explicitly."
        )

    parser = configparser.ConfigParser()
    parser.read(config_path)

    try:
        return parser.get("dashboard", "category_name")
    except (configparser.NoSectionError, configparser.NoOptionError) as exc:
        raise ValueError(
            "Config file must contain a [dashboard] section with a "
            "'category_name' key."
        ) from exc


# ---------------------------------------------------------------------------
# Data access
# ---------------------------------------------------------------------------

@dataclass
class Post:
    id: int
    title: str
    author: str
    category: str
    created_at: str
    body: str


def fetch_posts_by_category(
    category_name: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> List[Post]:
    """
    Pull all posts belonging to the given category using a parameterized
    SQL SELECT query (never string-interpolate user/config input into SQL).
    """
    query = """
        SELECT id, title, author, category, created_at, body
        FROM posts
        WHERE category = ?
        ORDER BY created_at DESC
    """

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.execute(query, (category_name,))
        rows = cursor.fetchall()

    return [
        Post(
            id=row["id"],
            title=row["title"],
            author=row["author"],
            category=row["category"],
            created_at=row["created_at"],
            body=row["body"],
        )
        for row in rows
    ]


# ---------------------------------------------------------------------------
# Dashboard rendering (simple console output)
# ---------------------------------------------------------------------------

def render_dashboard(category_name: str, posts: List[Post]) -> None:
    print(f"\n=== Forum Dashboard: '{category_name}' ({len(posts)} posts) ===\n")

    if not posts:
        print("No posts found in this category.")
        return

    for post in posts:
        print(f"[{post.id}] {post.title}")
        print(f"    by {post.author}  |  {post.created_at}")
        preview = post.body[:100] + ("..." if len(post.body) > 100 else "")
        print(f"    {preview}\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    arg_parser = argparse.ArgumentParser(description="Forum dashboard category filter")
    arg_parser.add_argument(
        "--config", type=Path, default=DEFAULT_CONFIG_PATH,
        help="Path to configuration file (default: config.ini)"
    )
    arg_parser.add_argument(
        "--category", type=str, default=None,
        help="Override the category_name from config"
    )
    arg_parser.add_argument(
        "--db", type=Path, default=DEFAULT_DB_PATH,
        help="Path to SQLite database file (default: forum.db)"
    )
    args = arg_parser.parse_args()

    category_name: Optional[str] = args.category
    if category_name is None:
        category_name = load_category_from_config(args.config)

    posts = fetch_posts_by_category(category_name, args.db)
    render_dashboard(category_name, posts)


if __name__ == "__main__":
    main()