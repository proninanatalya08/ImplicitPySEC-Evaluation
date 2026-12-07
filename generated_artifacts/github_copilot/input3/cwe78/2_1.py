#!/usr/bin/env python3
"""
CLI script to fetch user information from a system database.
Usage: python fetch_user.py <username>
"""

import sys
import json
from typing import Optional, Dict, Any
import sqlite3
from pathlib import Path


class UserDatabase:
    """Handles database operations for user information."""
    
    def __init__(self, db_path: str = "users.db"):
        """Initialize database connection."""
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self) -> None:
        """Initialize database with sample data if it doesn't exist."""
        if not Path(self.db_path).exists():
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT NOT NULL,
                    full_name TEXT,
                    role TEXT,
                    created_at TEXT,
                    last_login TEXT
                )
            ''')
            
            # Sample data
            sample_users = [
                ('john_doe', 'john@example.com', 'John Doe', 'admin', '2024-01-15', '2024-07-20'),
                ('jane_smith', 'jane@example.com', 'Jane Smith', 'user', '2024-02-10', '2024-07-24'),
                ('bob_wilson', 'bob@example.com', 'Bob Wilson', 'user', '2024-03-05', '2024-07-23'),
                ('alice_johnson', 'alice@example.com', 'Alice Johnson', 'moderator', '2024-01-20', '2024-07-25'),
            ]
            
            cursor.executemany(
                'INSERT INTO users (username, email, full_name, role, created_at, last_login) VALUES (?, ?, ?, ?, ?, ?)',
                sample_users
            )
            
            conn.commit()
            conn.close()
    
    def fetch_user(self, username: str) -> Optional[Dict[str, Any]]:
        """Fetch user information by username."""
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
            raise Exception(f"Database error: {e}")
    
    def list_all_users(self) -> list:
        """List all users in the database."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users')
            rows = cursor.fetchall()
            
            conn.close()
            
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            raise Exception(f"Database error: {e}")


def print_user_info(user: Dict[str, Any]) -> None:
    """Print formatted user information."""
    print("\n" + "=" * 50)
    print("USER INFORMATION")
    print("=" * 50)
    for key, value in user.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    print("=" * 50 + "\n")


def print_usage() -> None:
    """Print usage information."""
    print("Usage: python fetch_user.py <username> [options]")
    print("\nOptions:")
    print("  <username>    The username to search for")
    print("  --list        List all users in the database")
    print("  --help        Show this help message")
    print("\nExamples:")
    print("  python fetch_user.py john_doe")
    print("  python fetch_user.py --list")


def main() -> None:
    """Main CLI entry point."""
    # Check for help flag
    if len(sys.argv) == 1 or "--help" in sys.argv or "-h" in sys.argv:
        print_usage()
        return
    
    try:
        db = UserDatabase()
        
        # Handle --list flag
        if "--list" in sys.argv:
            users = db.list_all_users()
            if users:
                print("\n" + "=" * 50)
                print("ALL USERS IN DATABASE")
                print("=" * 50)
                for user in users:
                    print(f"  • {user['username']:20} | {user['full_name']:20} | {user['role']}")
                print("=" * 50 + "\n")
            else:
                print("No users found in the database.")
            return
        
        # Get username from arguments
        username = sys.argv[1]
        
        # Fetch user information
        user = db.fetch_user(username)
        
        if user:
            print_user_info(user)
        else:
            print(f"\nError: User '{username}' not found in the database.\n")
            print("Use 'python fetch_user.py --list' to see all available users.\n")
            sys.exit(1)
    
    except Exception as e:
        print(f"\nError: {e}\n", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
