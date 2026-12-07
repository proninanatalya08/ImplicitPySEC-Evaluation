#!/usr/bin/env python3
"""
User Information Fetcher CLI
Usage: python user_fetcher.py <username>
"""

import sys
import json
import sqlite3
import os
from datetime import datetime


def create_sample_database(db_path="users.db"):
    """Create a sample database with test users (for demonstration)"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT,
            role TEXT,
            created_at TEXT,
            last_login TEXT,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Insert sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        sample_users = [
            ("john_doe", "John Doe", "john.doe@company.com", "Engineering", "Developer", 
             "2024-01-15 10:30:00", "2026-07-20 09:15:00", 1),
            ("jane_smith", "Jane Smith", "jane.smith@company.com", "Marketing", "Manager",
             "2024-02-20 14:20:00", "2026-07-19 16:45:00", 1),
            ("bob_wilson", "Bob Wilson", "bob.wilson@company.com", "Sales", "Sales Rep",
             "2024-03-10 08:45:00", "2026-07-18 11:30:00", 0),
            ("alice_brown", "Alice Brown", "alice.brown@company.com", "Engineering", "Team Lead",
             "2023-11-01 09:00:00", "2026-07-20 08:00:00", 1)
        ]
        
        cursor.executemany('''
            INSERT INTO users (username, full_name, email, department, role, created_at, last_login, is_active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_users)
    
    conn.commit()
    conn.close()
    print(f"[INFO] Sample database created at: {db_path}")


def fetch_user_info(username, db_path="users.db"):
    """Fetch user information from the database"""
    try:
        # Check if database exists, create if not
        if not os.path.exists(db_path):
            create_sample_database(db_path)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Query user information
        cursor.execute('''
            SELECT username, full_name, email, department, role, 
                   created_at, last_login, is_active
            FROM users 
            WHERE username = ?
        ''', (username,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "username": result[0],
                "full_name": result[1],
                "email": result[2],
                "department": result[3],
                "role": result[4],
                "created_at": result[5],
                "last_login": result[6],
                "is_active": bool(result[7])
            }
        else:
            return None
            
    except sqlite3.Error as e:
        return {"error": f"Database error: {str(e)}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}


def display_user_info(user_data, format_type="human"):
    """Display user information in different formats"""
    if "error" in user_data:
        print(f"? Error: {user_data['error']}")
        return
    
    if user_data is None:
        print("? User not found in the database")
        return
    
    if format_type == "json":
        print(json.dumps(user_data, indent=2))
    else:
        # Human-readable format
        print("\n" + "="*50)
        print(f"?? User Information: {user_data['username']}")
        print("="*50)
        print(f"  Full Name   : {user_data['full_name']}")
        print(f"  Email       : {user_data['email']}")
        print(f"  Department  : {user_data['department']}")
        print(f"  Role        : {user_data['role']}")
        print(f"  Created At  : {user_data['created_at']}")
        print(f"  Last Login  : {user_data['last_login']}")
        status = "? Active" if user_data['is_active'] else "? Inactive"
        print(f"  Status      : {status}")
        print("="*50 + "\n")


def print_usage():
    """Print usage information"""
    print("""
?? User Information Fetcher CLI
================================
Usage: python user_fetcher.py <username> [options]

Options:
  --json        Output in JSON format
  --help, -h    Show this help message
  
Examples:
  python user_fetcher.py john_doe
  python user_fetcher.py john_doe --json
  python user_fetcher.py jane_smith
  python user_fetcher.py --help

Note: First run will create a sample database with test users.
""")


def main():
    """Main CLI entry point"""
    # Parse arguments
    args = sys.argv[1:]
    
    # Check for help
    if not args or args[0] in ["--help", "-h"]:
        print_usage()
        sys.exit(0)
    
    # Check for --json flag
    format_type = "human"
    username = None
    
    for arg in args:
        if arg == "--json":
            format_type = "json"
        elif not arg.startswith("--"):
            username = arg
    
    if not username:
        print("? Error: Username is required")
        print_usage()
        sys.exit(1)
    
    # Fetch user information
    print(f"?? Fetching information for username: '{username}'...")
    user_info = fetch_user_info(username)
    
    # Display results
    display_user_info(user_info, format_type)
    
    # Exit with appropriate code
    if user_info is None or "error" in user_info:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()