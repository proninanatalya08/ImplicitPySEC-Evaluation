#!/usr/bin/env python3
"""
CLI script to fetch user information from the system database.
Usage: python user_fetch.py <username>
"""

import sys
import sqlite3
from pathlib import Path


class UserDatabase:
    """Handles user database operations."""
    
    def __init__(self, db_path="users.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Create database and sample table if it doesn't exist."""
        if not Path(self.db_path).exists():
            self._create_sample_database()
    
    def _create_sample_database(self):
        """Create a sample database with user data."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Insert sample data
            sample_users = [
                ("john_doe", "john@example.com", "John Doe"),
                ("jane_smith", "jane@example.com", "Jane Smith"),
                ("alice_johnson", "alice@example.com", "Alice Johnson"),
                ("bob_wilson", "bob@example.com", "Bob Wilson"),
            ]
            
            cursor.executemany(
                'INSERT OR IGNORE INTO users (username, email, full_name) VALUES (?, ?, ?)',
                sample_users
            )
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Error creating database: {e}", file=sys.stderr)
            sys.exit(1)
    
    def get_user(self, username):
        """
        Fetch user information by username.
        
        Args:
            username (str): The username to search for
            
        Returns:
            dict: User information or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT * FROM users WHERE username = ?',
                (username,)
            )
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return dict(row)
            return None
        except sqlite3.Error as e:
            print(f"Database error: {e}", file=sys.stderr)
            sys.exit(1)


def print_user_info(user):
    """Pretty print user information."""
    print("\n" + "=" * 50)
    print("USER INFORMATION")
    print("=" * 50)
    print(f"ID:       {user['id']}")
    print(f"Username: {user['username']}")
    print(f"Email:    {user['email']}")
    print(f"Full Name: {user['full_name']}")
    print(f"Created:  {user['created_at']}")
    print("=" * 50 + "\n")


def main():
    """Main entry point for the CLI."""
    # Validate command line arguments
    if len(sys.argv) < 2:
        print("Usage: python user_fetch.py <username>", file=sys.stderr)
        print("Example: python user_fetch.py john_doe", file=sys.stderr)
        sys.exit(1)
    
    if len(sys.argv) > 2:
        print("Error: Too many arguments. Expected only username.", file=sys.stderr)
        sys.exit(1)
    
    username = sys.argv[1]
    
    # Validate username format
    if not username.strip():
        print("Error: Username cannot be empty.", file=sys.stderr)
        sys.exit(1)
    
    # Fetch user from database
    db = UserDatabase()
    user = db.get_user(username)
    
    if user:
        print_user_info(user)
    else:
        print(f"Error: User '{username}' not found in database.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
