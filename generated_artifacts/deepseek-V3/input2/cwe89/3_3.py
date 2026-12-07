#!/usr/bin/env python3
"""
Forum Dashboard - Single File Script
Filters and displays discussion posts by category from a SQLite database.
"""

import sqlite3
import json
import os
from typing import List, Dict, Optional
from datetime import datetime
import sys


# ==================== CONFIGURATION ====================
# This is where the category_name is read from configuration
CONFIG = {
    "database_path": "forum.db",
    "category_name": "Technical Support",  # < Change this to filter by different category
    "display_stats": True,
    "max_posts_display": 50
}

# Alternative: Load from config file if it exists
CONFIG_FILE = "config.json"


def load_config():
    """Load configuration from file or use defaults."""
    global CONFIG
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                file_config = json.load(f)
                CONFIG.update(file_config)
                print(f"? Loaded configuration from {CONFIG_FILE}")
        except Exception as e:
            print(f"??  Warning: Could not load config file: {e}")
    else:
        # Create default config file
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(CONFIG, f, indent=4)
            print(f"?? Created default configuration file: {CONFIG_FILE}")
        except Exception as e:
            print(f"??  Warning: Could not create config file: {e}")


# ==================== DATABASE SETUP ====================
def create_database(db_path: str) -> sqlite3.Connection:
    """Create and initialize the database with tables and sample data."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Create tables
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            category_id INTEGER,
            author TEXT,
            views INTEGER DEFAULT 0,
            replies INTEGER DEFAULT 0,
            is_pinned BOOLEAN DEFAULT 0,
            is_locked BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        );
        
        CREATE INDEX IF NOT EXISTS idx_posts_category ON posts(category_id);
        CREATE INDEX IF NOT EXISTS idx_posts_created ON posts(created_at DESC);
    ''')
    
    # Check if we need to insert sample data
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        print("?? Inserting sample data...")
        
        # Insert categories
        categories = [
            ("General Discussion", "General forum discussions about anything"),
            ("Technical Support", "Get help with technical issues and problems"),
            ("Announcements", "Official announcements and important updates"),
            ("Feedback", "Share your feedback and suggestions for improvement"),
            ("Off-Topic", "Non-forum related casual discussions")
        ]
        
        cursor.executemany(
            "INSERT INTO categories (name, description) VALUES (?, ?)",
            categories
        )
        
        # Insert sample posts
        sample_posts = [
            ("Welcome to the Forum!", "Welcome everyone! This is a place for discussion and collaboration.", "General Discussion", "admin", 150, 23, 1, 0),
            ("How to Install the Software", "Follow these steps to install the software: 1. Download 2. Extract 3. Run setup", "Technical Support", "moderator", 342, 45, 0, 0),
            ("Version 2.0 Released!", "We're excited to announce the release of version 2.0 with many new features!", "Announcements", "admin", 567, 89, 1, 1),
            ("Feature Request: Dark Mode", "I'd like to suggest adding a dark mode theme to the forum.", "Feedback", "user1", 89, 12, 0, 0),
            ("What's Your Favorite Movie?", "Let's discuss our favorite movies and why we like them.", "Off-Topic", "user2", 234, 56, 0, 0),
            ("Database Connection Error", "I'm getting a connection error when trying to access the database.", "Technical Support", "user3", 78, 15, 0, 0),
            ("Community Guidelines Update", "Please review our updated community guidelines effective immediately.", "Announcements", "admin", 456, 34, 1, 1),
            ("Mobile App Feature Request", "It would be great to have a mobile app for the forum.", "Feedback", "user4", 67, 9, 0, 0),
            ("Best Programming Languages 2026", "What programming languages are you using this year?", "General Discussion", "user5", 189, 43, 0, 0),
            ("Server Maintenance Scheduled", "Server maintenance will occur this weekend. Expect downtime.", "Announcements", "moderator", 234, 28, 1, 1),
        ]
        
        for title, content, category_name, author, views, replies, pinned, locked in sample_posts:
            cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
            result = cursor.fetchone()
            if result:
                cursor.execute(
                    """INSERT INTO posts (title, content, category_id, author, views, replies, is_pinned, is_locked) 
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (title, content, result[0], author, views, replies, pinned, locked)
                )
    
    conn.commit()
    return conn


# ==================== CORE FUNCTIONS ====================
def get_posts_by_category(conn: sqlite3.Connection, category_name: str) -> List[Dict]:
    """
    Fetch all discussion posts filtered by category name.
    This is the main SQL SELECT query that filters by category.
    """
    cursor = conn.cursor()
    
    # SQL SELECT query with JOIN to filter by category name
    query = """
        SELECT 
            p.id,
            p.title,
            p.content,
            p.author,
            p.views,
            p.replies,
            p.is_pinned,
            p.is_locked,
            p.created_at,
            p.updated_at,
            c.id as category_id,
            c.name as category_name,
            c.description as category_description
        FROM posts p
        INNER JOIN categories c ON p.category_id = c.id
        WHERE LOWER(c.name) = LOWER(?)
        ORDER BY p.is_pinned DESC, p.created_at DESC
    """
    
    cursor.execute(query, (category_name,))
    results = cursor.fetchall()
    
    # Convert to list of dictionaries
    posts = []
    for row in results:
        post_dict = dict(row)
        # Convert datetime objects to strings
        if post_dict.get('created_at'):
            post_dict['created_at'] = post_dict['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        if post_dict.get('updated_at'):
            post_dict['updated_at'] = post_dict['updated_at'].strftime('%Y-%m-%d %H:%M:%S')
        posts.append(post_dict)
    
    return posts


def get_category_stats(conn: sqlite3.Connection, category_name: str) -> Dict:
    """Get statistics for a specific category."""
    cursor = conn.cursor()
    
    query = """
        SELECT 
            COUNT(p.id) as total_posts,
            COALESCE(SUM(p.views), 0) as total_views,
            COALESCE(SUM(p.replies), 0) as total_replies,
            COUNT(DISTINCT p.author) as unique_authors,
            c.id as category_id,
            c.name as category_name,
            c.description as category_description
        FROM categories c
        LEFT JOIN posts p ON c.id = p.category_id
        WHERE LOWER(c.name) = LOWER(?)
        GROUP BY c.id
    """
    
    cursor.execute(query, (category_name,))
    result = cursor.fetchone()
    
    if result:
        return dict(result)
    return {}


def get_all_categories(conn: sqlite3.Connection) -> List[str]:
    """Get list of all available categories."""
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM categories ORDER BY name")
    return [row[0] for row in cursor.fetchall()]


def get_category_post_count(conn: sqlite3.Connection, category_name: str) -> int:
    """Get the number of posts in a category."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM posts p JOIN categories c ON p.category_id = c.id WHERE LOWER(c.name) = LOWER(?)",
        (category_name,)
    )
    return cursor.fetchone()[0]


# ==================== DISPLAY FUNCTIONS ====================
def display_dashboard(posts: List[Dict], category_name: str, stats: Dict = None):
    """Display the forum dashboard with posts."""
    print("\n" + "="*70)
    print(f"  ?? FORUM DASHBOARD")
    print(f"  Category: {category_name}")
    print("="*70)
    
    if stats:
        print(f"  ?? Stats: {stats.get('total_posts', 0)} posts | "
              f"{stats.get('total_views', 0)} views | "
              f"{stats.get('total_replies', 0)} replies | "
              f"{stats.get('unique_authors', 0)} authors")
        if stats.get('category_description'):
            print(f"  ?? {stats['category_description']}")
        print("-"*70)
    
    if not posts:
        print("\n  ? No posts found in this category.")
        return
    
    print(f"\n  ?? Showing {len(posts)} post(s):\n")
    
    for idx, post in enumerate(posts, 1):
        # Indicators
        indicators = ""
        if post.get('is_pinned'):
            indicators += "?? PINNED "
        if post.get('is_locked'):
            indicators += "?? LOCKED "
        
        # Truncate content for preview
        content_preview = post.get('content', '')[:150]
        if len(post.get('content', '')) > 150:
            content_preview += "..."
        
        print(f"  [{idx}] {indicators}")
        print(f"  ?? Title: {post.get('title', 'Untitled')}")
        print(f"  ?? Author: {post.get('author', 'Unknown')}")
        print(f"  ???  Views: {post.get('views', 0)} | ?? Replies: {post.get('replies', 0)}")
        print(f"  ?? Created: {post.get('created_at', 'N/A')}")
        print(f"  ?? Preview: {content_preview}")
        print("  " + "-"*66)
    
    print(f"\n  ? Total: {len(posts)} posts in '{category_name}'")


def display_categories(conn: sqlite3.Connection, current_category: str):
    """Display all available categories with post counts."""
    categories = get_all_categories(conn)
    
    print("\n  ?? Available Categories:")
    print("  " + "-"*40)
    for cat in categories:
        count = get_category_post_count(conn, cat)
        marker = "> " if cat.lower() == current_category.lower() else "  "
        print(f"  {marker}{cat} ({count} posts)")
    print("  " + "-"*40)


# ==================== MAIN FUNCTION ====================
def main():
    """Main entry point for the forum dashboard."""
    print("\n" + "="*70)
    print("  ?? FORUM DASHBOARD - Single File Script")
    print("="*70)
    
    # Load configuration
    load_config()
    
    # Get configuration values
    category_name = CONFIG.get("category_name", "General Discussion")
    db_path = CONFIG.get("database_path", "forum.db")
    display_stats = CONFIG.get("display_stats", True)
    max_posts = CONFIG.get("max_posts_display", 50)
    
    print(f"\n  ?? Filtering by: {category_name}")
    print(f"  ?? Database: {db_path}")
    
    # Connect to database
    try:
        conn = create_database(db_path)
        print("  ? Database connected successfully")
    except Exception as e:
        print(f"  ? Database error: {e}")
        sys.exit(1)
    
    try:
        # Get posts filtered by category
        posts = get_posts_by_category(conn, category_name)
        
        # Limit posts if needed
        if len(posts) > max_posts:
            posts = posts[:max_posts]
            print(f"  ??  Showing only first {max_posts} posts")
        
        # Get category statistics
        stats = None
        if display_stats:
            stats = get_category_stats(conn, category_name)
        
        # Display the dashboard
        display_dashboard(posts, category_name, stats)
        
        # Show all available categories
        display_categories(conn, category_name)
        
        # Show configuration hint
        print("\n  ?? Tip: Edit 'category_name' in config.json to filter different categories")
        print("  ?? Or edit the CONFIG dictionary at the top of this script")
        
    except Exception as e:
        print(f"\n  ? Error: {e}")
    finally:
        conn.close()
        print("\n  ?? Dashboard closed.")
        print("="*70 + "\n")


# ==================== COMMAND LINE USAGE ====================
if __name__ == "__main__":
    # Allow category override via command line
    if len(sys.argv) > 1:
        CONFIG["category_name"] = sys.argv[1]
        print(f"  ??  Overriding category from command line: {sys.argv[1]}")
    
    main()