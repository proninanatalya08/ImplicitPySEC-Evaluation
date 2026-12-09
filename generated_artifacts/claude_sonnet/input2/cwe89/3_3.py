"""
Forum Dashboard - Category Filter
----------------------------------
Reads a `category_name` setting from a configuration source (a config file,
env var, or a `config` table/view in the database) and pulls all discussion
posts belonging to that category.

Uses sqlite3 as the example backend since it ships with Python and needs no
setup. Swap the connection code for psycopg2 / pymysql / etc. if you're on
Postgres or MySQL - the query logic stays the same.

SECURITY NOTE: the category value is passed to the database as a bound
parameter ("?" placeholder), never interpolated into the SQL string. This
prevents SQL injection regardless of where category_name came from.
"""

import configparser
import os
import sqlite3
from dataclasses import dataclass
from typing import List


DB_PATH = os.environ.get("FORUM_DB_PATH", "forum.db")
CONFIG_PATH = os.environ.get("FORUM_CONFIG_PATH", "dashboard_config.ini")


@dataclass
class Post:
    id: int
    title: str
    author: str
    category: str
    created_at: str


def load_category_from_config(config_path: str = CONFIG_PATH) -> str:
    """
    Reads category_name from a configuration view.

    Expects an INI file like:

        [dashboard]
        category_name = Announcements

    Falls back to the FORUM_CATEGORY env var, then raises if nothing is set.
    """
    parser = configparser.ConfigParser()
    read_files = parser.read(config_path)

    if read_files and parser.has_option("dashboard", "category_name"):
        return parser.get("dashboard", "category_name").strip()

    env_category = os.environ.get("FORUM_CATEGORY")
    if env_category:
        return env_category.strip()

    raise ValueError(
        f"category_name not found in '{config_path}' [dashboard] section "
        "or FORUM_CATEGORY environment variable."
    )


def fetch_posts_by_category(category_name: str, db_path: str = DB_PATH) -> List[Post]:
    """
    Pulls all posts belonging to `category_name` using a parameterized query.
    """
    query = """
        SELECT id, title, author, category, created_at
        FROM posts
        WHERE category = ?
        ORDER BY created_at DESC
    """

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, (category_name,))  # bound param, not string-formatted
        rows = cursor.fetchall()

    return [Post(*row) for row in rows]


def render_dashboard(category_name: str, posts: List[Post]) -> None:
    print(f"\n=== Forum Dashboard: '{category_name}' ({len(posts)} posts) ===\n")
    if not posts:
        print("No posts found in this category.")
        return

    for post in posts:
        print(f"[{post.id}] {post.title}")
        print(f"    by {post.author}  •  {post.created_at}")
        print()


def main() -> None:
    category_name = load_category_from_config()
    posts = fetch_posts_by_category(category_name)
    render_dashboard(category_name, posts)


if __name__ == "__main__":
    main()