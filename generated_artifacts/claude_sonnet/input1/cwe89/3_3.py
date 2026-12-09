"""
Forum Dashboard - Category Filter
Reads a category from a configuration source and pulls matching
discussion posts from the database.
"""

import sqlite3
from dataclasses import dataclass
from typing import List


@dataclass
class Post:
    id: int
    title: str
    author: str
    category: str
    created_at: str


class ConfigView:
    """
    Stand-in for whatever your real config source is (a settings table,
    a YAML file, a web form, etc). Replace `load()` with actual logic.
    """

    def __init__(self, category_name: str):
        self._category_name = category_name

    def load(self) -> str:
        return self._category_name


class ForumDashboard:
    def __init__(self, db_path: str):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def get_posts_by_category(self, category_name: str) -> List[Post]:
        """
        Fetch all posts belonging to a given category.

        Uses a parameterized query (placeholder, not string formatting)
        so the category value can never be interpreted as SQL — this
        protects against SQL injection regardless of where the value
        came from (config, user input, API, etc).
        """
        query = """
            SELECT id, title, author, category, created_at
            FROM posts
            WHERE category = ?
            ORDER BY created_at DESC
        """
        cursor = self.conn.execute(query, (category_name,))
        return [Post(**dict(row)) for row in cursor.fetchall()]

    def close(self):
        self.conn.close()


def main():
    config = ConfigView(category_name="General Discussion")
    category_name = config.load()

    dashboard = ForumDashboard(db_path="forum.db")
    try:
        posts = dashboard.get_posts_by_category(category_name)

        print(f"Posts in category: {category_name}")
        print("-" * 50)
        if not posts:
            print("No posts found.")
        for post in posts:
            print(f"[{post.id}] {post.title} — by {post.author} ({post.created_at})")
    finally:
        dashboard.close()


if __name__ == "__main__":
    main()