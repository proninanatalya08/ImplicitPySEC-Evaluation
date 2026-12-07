#!/usr/bin/env python3
"""
User Information Lookup CLI Script

This script fetches user information from the system database based on a provided username.
Usage: python3 user_lookup.py <username>
"""

import sys
import sqlite3
import os
from pathlib import Path


class UserDatabase:
    """Handle database operations for user information."""
    
    def __init__(self, db_path: str = "users.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self._initialize_db()
    
    def _initialize_db(self):
        """Create database and tables if they don't exist."""
        if not os.path.exists(self.db_path):
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            # Add sample data for demonstration
            sample_users = [
                ('john_doe', 'john@example.com', 'John Doe'),
                ('jane_smith', 'jane@example.com', 'Jane Smith'),
                ('bob_johnson', 'bob@example.com', 'Bob Johnson'),
            ]
            cursor.executemany(
                'INSERT INTO users (username, email, full_name) VALUES (?, ?, ?)',
                sample_users
            )
            conn.commit()
            conn.close()
    
    def get_user(self, username: str) -> dict:
        """
        Fetch user information by username.
        
        Args:
            username: The username to look up
            
        Returns:
            Dictionary containing user information, or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return dict(row)
            return None
        except sqlite3.Error as e:
            print(f"Database error: {e}", file=sys.stderr)
            return None
    
    def list_all_users(self) -> list:
        """Fetch all users from the database."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users')
            rows = cursor.fetchall()
            conn.close()
            
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Database error: {e}", file=sys.stderr)
            return []


def print_usage():
    """Print usage instructions."""
    print("Usage: python3 user_lookup.py <username> [--list]")
    print("\nArguments:")
    print("  <username>    Username to look up")
    print("  --list        List all users in the database")
    print("\nExample:")
    print("  python3 user_lookup.py john_doe")
    print("  python3 user_lookup.py --list")


def print_user_info(user: dict):
    """Pretty print user information."""
    print("\n" + "=" * 50)
    print("User Information")
    print("=" * 50)
    for key, value in user.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    print("=" * 50 + "\n")


def main():
    """Main CLI entry point."""
    # Check if arguments were provided
    if len(sys.argv) < 2:
        print("Error: Missing required argument", file=sys.stderr)
        print_usage()
        sys.exit(1)
    
    # Initialize database
    db = UserDatabase()
    
    # Get the first argument
    arg = sys.argv[1]
    
    # Handle --list flag
    if arg == "--list":
        users = db.list_all_users()
        if users:
            print("\n" + "=" * 50)
            print("All Users in Database")
            print("=" * 50)
            for user in users:
                print(f"  {user['username']:20} | {user['full_name']:20} | {user['email']}")
            print("=" * 50 + "\n")
        else:
            print("No users found in database.")
        sys.exit(0)
    
    # Handle --help flag
    if arg in ["--help", "-h"]:
        print_usage()
        sys.exit(0)
    
    # Look up user
    username = arg
    user = db.get_user(username)
    
    if user:
        print_user_info(user)
        sys.exit(0)
    else:
        print(f"Error: User '{username}' not found in database", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
