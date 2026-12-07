#!/usr/bin/env python3
"""
Forum Dashboard Script
Filters discussion posts by category from configuration.
Reads category_name from a configuration view and retrieves related records.
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime


class ForumDashboard:
    """Manages forum dashboard with category-based filtering."""

    def __init__(self, db_path: str = "forum.db", config_path: str = "config.json"):
        """
        Initialize the forum dashboard.

        Args:
            db_path: Path to the SQLite database file
            config_path: Path to the configuration file
        """
        self.db_path = db_path
        self.config_path = config_path
        self.connection = None
        self.category_name = None
        self._load_configuration()
        self._connect_database()

    def _load_configuration(self) -> None:
        """Load category_name from configuration view or config file."""
        try:
            if Path(self.config_path).exists():
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    self.category_name = config.get('category_name', 'General')
                    print(f"Configuration loaded. Category: {self.category_name}")
            else:
                self.category_name = 'General'
                print("Config file not found. Using default category: General")
                self._create_default_config()
        except Exception as e:
            print(f"Error loading configuration: {e}")
            self.category_name = 'General'

    def _create_default_config(self) -> None:
        """Create a default configuration file."""
        default_config = {
            'category_name': 'General',
            'posts_per_page': 10,
            'sort_order': 'DESC',
            'database': 'forum.db'
        }
        try:
            with open(self.config_path, 'w') as f:
                json.dump(default_config, f, indent=2)
            print(f"Default configuration created at {self.config_path}")
        except Exception as e:
            print(f"Error creating default configuration: {e}")

    def _connect_database(self) -> None:
        """Establish connection to SQLite database."""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            print(f"Connected to database: {self.db_path}")
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            raise

    def _initialize_schema(self) -> None:
        """Create database tables if they don't exist."""
        if not self.connection:
            return

        cursor = self.connection.cursor()

        # Create categories table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                author TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                views INTEGER DEFAULT 0,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')

        # Create comments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                author TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id)
            )
        ''')

        self.connection.commit()
        print("Database schema initialized")

    def get_posts_by_category(self, category_name: Optional[str] = None) -> List[Dict]:
        """
        Retrieve all posts for a specific category using SQL SELECT.

        Args:
            category_name: Category name to filter by (uses self.category_name if None)

        Returns:
            List of post records as dictionaries
        """
        if not self.connection:
            return []

        category = category_name or self.category_name

        query = '''
            SELECT 
                p.id,
                p.title,
                p.content,
                c.name as category,
                p.author,
                p.created_at,
                p.updated_at,
                p.views
            FROM posts p
            INNER JOIN categories c ON p.category_id = c.id
            WHERE c.name = ?
            ORDER BY p.created_at DESC
        '''

        cursor = self.connection.cursor()
        cursor.execute(query, (category,))
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_posts_with_comments(self, category_name: Optional[str] = None) -> List[Dict]:
        """
        Retrieve posts with comment counts for a specific category.

        Args:
            category_name: Category name to filter by (uses self.category_name if None)

        Returns:
            List of post records with comment counts
        """
        if not self.connection:
            return []

        category = category_name or self.category_name

        query = '''
            SELECT 
                p.id,
                p.title,
                p.content,
                c.name as category,
                p.author,
                p.created_at,
                p.views,
                COUNT(cm.id) as comment_count
            FROM posts p
            INNER JOIN categories c ON p.category_id = c.id
            LEFT JOIN comments cm ON p.id = cm.post_id
            WHERE c.name = ?
            GROUP BY p.id
            ORDER BY p.created_at DESC
        '''

        cursor = self.connection.cursor()
        cursor.execute(query, (category,))
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_all_categories(self) -> List[Dict]:
        """Retrieve all available categories."""
        if not self.connection:
            return []

        query = '''
            SELECT 
                id,
                name,
                description,
                (SELECT COUNT(*) FROM posts WHERE category_id = categories.id) as post_count
            FROM categories
            ORDER BY name ASC
        '''

        cursor = self.connection.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_category_stats(self, category_name: Optional[str] = None) -> Dict:
        """
        Get statistics for a specific category.

        Args:
            category_name: Category name (uses self.category_name if None)

        Returns:
            Dictionary with category statistics
        """
        if not self.connection:
            return {}

        category = category_name or self.category_name

        query = '''
            SELECT 
                c.name,
                COUNT(p.id) as total_posts,
                SUM(p.views) as total_views,
                COUNT(DISTINCT p.author) as unique_authors,
                COUNT(cm.id) as total_comments,
                MAX(p.created_at) as latest_post_date
            FROM categories c
            LEFT JOIN posts p ON c.id = p.category_id
            LEFT JOIN comments cm ON p.id = cm.post_id
            WHERE c.name = ?
            GROUP BY c.id, c.name
        '''

        cursor = self.connection.cursor()
        cursor.execute(query, (category,))
        row = cursor.fetchone()

        return dict(row) if row else {}

    def set_category(self, category_name: str) -> None:
        """
        Update the active category from configuration.

        Args:
            category_name: New category name
        """
        self.category_name = category_name
        try:
            config = {}
            if Path(self.config_path).exists():
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
            config['category_name'] = category_name
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"Category updated to: {category_name}")
        except Exception as e:
            print(f"Error updating category: {e}")

    def display_dashboard(self, limit: int = 10) -> None:
        """Display the forum dashboard for the current category."""
        print("\n" + "="*80)
        print(f"FORUM DASHBOARD - Category: {self.category_name}")
        print("="*80)

        # Display category stats
        stats = self.get_category_stats()
        if stats:
            print(f"\nCategory Statistics:")
            print(f"  Total Posts: {stats.get('total_posts', 0)}")
            print(f"  Total Views: {stats.get('total_views', 0)}")
            print(f"  Unique Authors: {stats.get('unique_authors', 0)}")
            print(f"  Total Comments: {stats.get('total_comments', 0)}")

        # Display posts
        posts = self.get_posts_with_comments()
        print(f"\nRecent Posts ({len(posts)} total):\n")

        for idx, post in enumerate(posts[:limit], 1):
            print(f"{idx}. {post['title']}")
            print(f"   Author: {post['author']} | Views: {post['views']} | Comments: {post['comment_count']}")
            print(f"   Posted: {post['created_at']}\n")

        print("="*80 + "\n")

    def close(self) -> None:
        """Close the database connection."""
        if self.connection:
            self.connection.close()
            print("Database connection closed")

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()


def main():
    """Main entry point for the forum dashboard."""
    with ForumDashboard() as dashboard:
        dashboard._initialize_schema()
        dashboard.display_dashboard()


if __name__ == "__main__":
    main()